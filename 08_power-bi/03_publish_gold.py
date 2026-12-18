# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Publish Gold for Power BI
# MAGIC Copies the four Gold Delta folders into Unity Catalog tables, which the Azure Databricks connector can list.

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write the Gold tables to Unity Catalog

# COMMAND ----------

schema = "dbw_retail_vinu.retail"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema}")

for name in ["sales_summary", "store_performance", "category_performance", "customer_spend"]:
    df = spark.read.format("delta").load(f"{gold_path}/{name}")
    df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{schema}.{name}")
    print(f"{name}: {spark.table(f'{schema}.{name}').count()} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check
# MAGIC Totals must match Silver: 134,570.74 sales and 101 units.

# COMMAND ----------

display(spark.sql(f"""
    SELECT ROUND(SUM(total_sales_amount), 2) AS total_sales,
           SUM(total_quantity_sold) AS total_units
    FROM {schema}.sales_summary
"""))  # 134570.74 and 101
