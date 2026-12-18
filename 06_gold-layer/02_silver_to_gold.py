# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Silver to Gold
# MAGIC Builds four aggregate Delta tables for reporting from `silver/retail_transactions`.

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

from pyspark.sql.functions import (
    avg, col, count, countDistinct, round as _round, sum as _sum,
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read Silver

# COMMAND ----------

df_silver = spark.read.format("delta").load(f"{silver_path}/retail_transactions")
print("Silver rows:", df_silver.count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Sales summary
# MAGIC One row per date, product and store.

# COMMAND ----------

df_gold_sales = (df_silver
    .groupBy("transaction_date", "product_id", "product_name", "category",
             "store_id", "store_name", "location")
    .agg(
        _sum("quantity").alias("total_quantity_sold"),
        _round(_sum("total_amount"), 2).alias("total_sales_amount"),
        count("transaction_id").alias("number_of_transactions"),
        _round(avg("total_amount"), 2).alias("average_transaction_value")))

display(df_gold_sales.orderBy("transaction_date", "store_id", "product_id"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Store performance

# COMMAND ----------

df_gold_store = (df_silver
    .groupBy("store_id", "store_name", "location")
    .agg(
        _round(_sum("total_amount"), 2).alias("total_sales"),
        _sum("quantity").alias("units_sold"),
        countDistinct("customer_id").alias("unique_customers")))

display(df_gold_store.orderBy(col("total_sales").desc()))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Category performance

# COMMAND ----------

df_gold_category = (df_silver
    .groupBy("category")
    .agg(
        _round(_sum("total_amount"), 2).alias("total_sales"),
        _sum("quantity").alias("units_sold")))

display(df_gold_category.orderBy(col("total_sales").desc()))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Customer spend

# COMMAND ----------

df_gold_customer = (df_silver
    .groupBy("customer_id", "customer_name", "city")
    .agg(
        _round(_sum("total_amount"), 2).alias("lifetime_spend"),
        count("transaction_id").alias("orders")))

display(df_gold_customer.orderBy(col("lifetime_spend").desc()))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write Delta
# MAGIC Each table is written by path under `gold/`, so no table is registered.

# COMMAND ----------

gold_tables = {
    "sales_summary": df_gold_sales,
    "store_performance": df_gold_store,
    "category_performance": df_gold_category,
    "customer_spend": df_gold_customer,
}

for name, df in gold_tables.items():
    (df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .save(f"{gold_path}/{name}"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check
# MAGIC Read back what was written. Every table must add up to the Silver total of 134,570.74, and the store totals must match the build guide.

# COMMAND ----------

def read_gold(name):
    return spark.read.format("delta").load(f"{gold_path}/{name}")


# These values are for the sample data; update them if the source tables change
sales_columns = {
    "sales_summary": "total_sales_amount",
    "store_performance": "total_sales",
    "category_performance": "total_sales",
    "customer_spend": "lifetime_spend",
}

for name, column in sales_columns.items():
    df = read_gold(name)
    total = df.agg(_round(_sum(column), 2)).first()[0]
    print(f"{name}: {df.count()} rows, total sales {total}")
    assert total == 134570.74, f"{name} total is {total}"

expected_stores = {
    "Tech World Outlet": 42186.91,
    "High Street Store": 37333.92,
    "Mega Plaza": 29284.99,
    "Downtown Mini Store": 24072.92,
    "City Mall Store": 1692.00,
}
actual_stores = {r["store_name"]: r["total_sales"] for r in read_gold("store_performance").collect()}
assert actual_stores == expected_stores, f"Store check failed: {actual_stores}"
print("Gold check passed")
