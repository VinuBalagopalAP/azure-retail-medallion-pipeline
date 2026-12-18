# Databricks notebook source
storage_account = "storageretailvinu"
container = "retail"

spark.conf.set(
    f"fs.azure.account.key.{storage_account}.dfs.core.windows.net",
    dbutils.secrets.get(scope="retail-scope", key="adls-key"),
)

base_path = f"abfss://{container}@{storage_account}.dfs.core.windows.net"
bronze_path = f"{base_path}/bronze"
silver_path = f"{base_path}/silver"
gold_path = f"{base_path}/gold"

# COMMAND ----------

display(dbutils.fs.ls(bronze_path))  # customer, product, store, transaction
