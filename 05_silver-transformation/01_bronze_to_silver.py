# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Bronze to Silver
# MAGIC Cleans the four raw datasets and joins them into one Delta table at `silver/retail_transactions`.

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

from pyspark.sql.functions import (
    col, concat_ws, countDistinct, current_timestamp, initcap, lower,
    round as _round, sum as _sum, to_date, trim,
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read Bronze
# MAGIC The customers file is a JSON array over many lines, so it needs `multiline`.

# COMMAND ----------

df_transactions = spark.read.parquet(f"{bronze_path}/transaction/")
df_products = spark.read.parquet(f"{bronze_path}/product/")
df_stores = spark.read.parquet(f"{bronze_path}/store/")
df_customers = spark.read.option("multiline", "true").json(f"{bronze_path}/customer/")

for name, df in [("transactions", df_transactions), ("products", df_products),
                 ("stores", df_stores), ("customers", df_customers)]:
    print(name, df.count())
    df.printSchema()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Clean each dataset
# MAGIC Cast types, trim text, drop null keys and duplicates, keep only `quantity > 0`.

# COMMAND ----------

df_transactions = (df_transactions
    .select(
        col("transaction_id").cast("int"),
        col("customer_id").cast("int"),
        col("product_id").cast("int"),
        col("store_id").cast("int"),
        col("quantity").cast("int"),
        to_date(col("transaction_date")).alias("transaction_date"))
    .dropna(subset=["transaction_id", "customer_id", "product_id", "store_id"])
    .filter(col("quantity") > 0)
    .dropDuplicates(["transaction_id"]))

df_products = (df_products
    .select(
        col("product_id").cast("int"),
        trim(col("product_name")).alias("product_name"),
        initcap(trim(col("category"))).alias("category"),
        col("price").cast("double"))
    .dropna(subset=["product_id"])
    .dropDuplicates(["product_id"]))

df_stores = (df_stores
    .select(
        col("store_id").cast("int"),
        trim(col("store_name")).alias("store_name"),
        initcap(trim(col("location"))).alias("location"))
    .dropna(subset=["store_id"])
    .dropDuplicates(["store_id"]))

# phone is in the source but not needed for reporting, so it is left out
df_customers = (df_customers
    .select(
        col("customer_id").cast("int"),
        trim(col("first_name")).alias("first_name"),
        trim(col("last_name")).alias("last_name"),
        lower(trim(col("email"))).alias("email"),
        initcap(trim(col("city"))).alias("city"),
        to_date(col("registration_date")).alias("registration_date"))
    .withColumn("customer_name", concat_ws(" ", "first_name", "last_name"))
    .dropna(subset=["customer_id"])
    .dropDuplicates(["customer_id"]))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Orphan check
# MAGIC Transactions whose customer is missing from the JSON. The customers join below is a left join, so these sales are kept either way.

# COMMAND ----------

orphans = df_transactions.join(df_customers, "customer_id", "left_anti")
print("Transactions with no matching customer:", orphans.count())
display(orphans)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Join into one Silver table

# COMMAND ----------

df_silver = (df_transactions
    .join(df_products, "product_id", "inner")
    .join(df_stores, "store_id", "inner")
    .join(df_customers, "customer_id", "left")
    .withColumn("total_amount", _round(col("quantity") * col("price"), 2))
    .withColumn("silver_load_ts", current_timestamp())
    .select("transaction_id", "transaction_date",
            "customer_id", "customer_name", "email", "city",
            "product_id", "product_name", "category", "price",
            "store_id", "store_name", "location",
            "quantity", "total_amount", "silver_load_ts"))

display(df_silver)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write Delta
# MAGIC Gold reads this folder by path, so no table is registered.

# COMMAND ----------

silver_table_path = f"{silver_path}/retail_transactions"

(df_silver.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(silver_table_path))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check
# MAGIC Read back what was written. Expected: 30 rows, 101 units, 134,570.74 total sales, 21 distinct customers.

# COMMAND ----------

result = (spark.read.format("delta").load(silver_table_path)
    .agg(
        _sum("quantity").alias("units"),
        _round(_sum("total_amount"), 2).alias("total_sales"),
        countDistinct("customer_id").alias("customers"))
    .first())
rows = spark.read.format("delta").load(silver_table_path).count()
actual = (rows, result["units"], result["total_sales"], result["customers"])
print("rows, units, total sales, customers:", actual)

# These values are for the sample data; update them if the source tables change
assert actual == (30, 101, 134570.74, 21), f"Silver check failed: {actual}"
