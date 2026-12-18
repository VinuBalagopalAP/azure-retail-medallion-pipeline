# Setup notes

The whole build on one page: the process, how to rebuild it, what went wrong and what it costs. Click-by-click detail and screenshots are in each step's README. Built on 17 and 18 December 2026.

## Process

Azure SQL DB and a GitHub JSON file → ADF → Bronze → Silver → Gold (ADLS Gen2, processed in Databricks) → Unity Catalog → Dataflow Gen2 → Lakehouse → semantic model → Power BI report.

| Step | What it does | Result |
|---|---|---|
| [1. Azure resources](../01_azure-resources/README.md) | Resource group, SQL, storage, ADF, Databricks | `-vinu` resources |
| [2. SQL source](../02_sql-source/README.md) | Opens the firewall, creates and loads three tables | products 10, stores 5, transactions 30 |
| [3. Bronze](../03_bronze-ingestion/README.md) | `pl_bronze_ingestion` copies the sources unchanged | 3 Parquet files, 1 JSON (50 customers) |
| [4. Connection](../04_databricks-connection/README.md) | Key Vault, secret scope, cluster, `00_config` | Databricks can read the lake |
| [5. Silver](../05_silver-transformation/README.md) | Cleans and joins | 30 rows, 101 units, 134,570.74 sales, 21 customers |
| [6. Gold](../06_gold-layer/README.md) | Builds four aggregate tables | 30, 5, 4 and 21 rows |
| [7. Orchestration](../07_orchestration/README.md) | `pl_retail_master` runs Bronze, Silver, Gold | All green; trigger stopped |
| [8. Power BI](../08_power-bi/README.md) | Publishes Gold and builds the report | `rpt_retail_vinu` |

A Debug run of the master pipeline took 24s for Bronze, 1m 23s for Silver and 51s for Gold. The master pipeline stops at Gold: to update the report, then run `03_publish_gold`, the dataflow `df_gold_vinu`, and refresh.

## Rebuild checklist

Resource names, regions and sizes are in the [main README](../README.md#resources). Storage account, server and vault names are globally unique, so a rebuild may need new ones.

1. Create `rg-retail-vinu`.
2. Create the SQL server and database. Choose the compute deliberately: the portal default was Hyperscale at about 587 USD a month.
3. On the SQL **server**, allow selected networks, Azure services and your IP.
4. Run the four scripts in [`02_sql-source`](../02_sql-source/) in order.
5. Create the storage account with **hierarchical namespace** on (it cannot be changed later), then container `retail` with `bronze`, `silver`, `gold`.
6. Create Data Factory (the region defaults to East US) and Databricks (choose **Hybrid**, not Serverless).
7. Create Key Vault with **Vault access policy**, add the storage key as `adls-key`, and create the scope `retail-scope`.
8. Create the cluster (single node, Dedicated, 20 minute auto-terminate) and import the notebooks into `retail-pipeline`.
9. Recreate the ADF objects, by hand or from the [ARM template](../07_orchestration/README.md#arm-template).
10. Run `pl_retail_master`, then `03_publish_gold`.
11. Create the Fabric workspace, Lakehouse, dataflow, semantic model, measures and report.

### Values to supply again

None of these are stored in the repo.

| Value | Used by | Notes |
|---|---|---|
| SQL admin password | `ls_azuresql` | Login `vinuadmin` |
| Storage account key | `ls_adls`, Key Vault secret `adls-key` | |
| Databricks token for ADF | `ls_databricks` | Expires 17 January 2027 |
| Databricks token `powerbi-vinu` | Dataflow connection | Expires 25 December 2026 |
| Workspace URL, cluster ID, user in notebook paths | `ls_databricks`, `pl_retail_master` | Change with a new workspace or cluster |
| Server hostname and HTTP path | Dataflow connection | From the cluster's JDBC/ODBC tab |

A new storage account name needs changing in `00_config`. `03_publish_gold` writes to the catalog `dbw_retail_vinu`. A workspace with another name needs that changed.

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| Query editor could not connect | Server public access off, client IP not allowed | Change the **server** networking settings |
| ADF was in the wrong region | The form defaults to East US | Deleted and recreated in Central India |
| Dataset paths did not match the guide | Folders were plural | `folder_name` and `file_name` parameters, singular folders |
| Copy source value in the wrong box | `@item().table` typed into **Query** | Use **Table** and set the `table_name` value |
| `UC_HIVE_METASTORE_DISABLED_EXCEPTION` | Legacy Hive metastore is off | Read and write Delta by path; copy Gold to Unity Catalog |
| `run_bronze` failed: `tables` was a `String` | Value left empty in Execute Pipeline | Pass the list with `@json('[...]')` |
| `03_publish_gold` would not run as set up | Notebook attached to Serverless | Attach `cluster-retail-vinu` |
| Stores and categories showed identical values | Fields came from tables unrelated to the measures | Keep visual fields and measures on related data (`sales_summary`) |

## Security choices

- Key Vault uses an access policy because assigning RBAC roles needs rights on the shared subscription.
- ADF signs in to Databricks with a personal token because the cluster is Dedicated to one user.
- The lake is read with the storage account key. In production, use a service principal or a Unity Catalog external location.
- If a token or key appears in a screenshot, revoke it and create a new one. Redaction before commit is not enough on its own.

## Cost and cleanup

| Item | While idle | Action |
|---|---|---|
| SQL database | Provisioned compute bills continuously (about 8 USD a day as first configured). The tier after recreation is not confirmed. | Check the tier, or delete the database |
| Databricks cluster | Nothing once terminated | Leave auto-terminate on |
| NAT gateway in `databricks-rg-dbw-retail-vinu` | Small hourly charge | Removed with the workspace |
| Storage, Key Vault, ADF with trigger stopped | Little or nothing at this size | Keep, or delete with the group |
| Fabric trial | Time limited, about 8 days left on 18 December | Take any screenshots you need before it ends |

Before deleting `rg-retail-vinu`:

- The lake data, the ADF factory and the notebooks in the workspace go with it. The repo has the notebooks, SQL scripts, ARM template and a copy of the customers JSON.
- The Fabric workspace `ws-retail-vinu` is not in the resource group, so delete it separately if you want it gone.
- The Key Vault is soft-deleted for 90 days, which holds its name. Recover or purge it before reusing the name.
- [`rpt_retail_vinu.pbix`](../08_power-bi/rpt_retail_vinu.pbix) holds the layout only, not the data.
