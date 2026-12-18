# Azure Retail Medallion Pipeline

End-to-end retail data pipeline on Azure using the Bronze → Silver → Gold (medallion) architecture: ADF + ADLS Gen2 + Databricks + Power BI. Started 17 December 2026.

## Business requirement

Build a pipeline for a retail client with data from several sources, landed in a data lake.

- **Azure SQL DB:** `products` (10 rows), `stores` (5 rows), `transactions` (30 rows)
- **API (GitHub JSON):** customers

## Resources

The target region is Central India. The storage account is in India South Central (see the region column and [Step 1](01_azure-resources/README.md#5-resource-group-check)).

| Resource | Name | Region |
|---|---|---|
| Resource group | `rg-retail-vinu` | India South Central (metadata only) |
| Azure SQL server | `sql-retail-vinu` (`sql-retail-vinu.database.windows.net`) | Central India |
| Azure SQL Database | `retaildb-vinu` on `sql-retail-vinu` | Central India |
| Storage account (ADLS Gen2) | `storageretailvinu`, container `retail` (`bronze`, `silver`, `gold`) | India South Central |
| Container | `retail` with `bronze/`, `silver/`, `gold/` | |
| Data Factory | `adf-retail-vinu` | Central India |
| Databricks workspace | `dbw-retail-vinu` (Hybrid, Premium; managed group `databricks-rg-dbw-retail-vinu`) | Central India |
| Key Vault | `kv-retail-vinu` (secret `adls-key`) | Central India |
| Databricks cluster | `cluster-retail-vinu` (single node `Standard_D4ds_v5`, runtime 14.3 LTS) | Central India |
| Databricks secret scope | `retail-scope` (backed by `kv-retail-vinu`) | |
| ADF pipelines | `pl_bronze_ingestion`, `pl_retail_master` | |
| ADF trigger | `tr_daily_6am` (daily 06:00 India time, currently stopped) | |
| Databricks notebooks | `00_config`, `01_bronze_to_silver`, `02_silver_to_gold`, `03_publish_gold` | |
| Unity Catalog schema | `dbw_retail_vinu.retail` (copies of the four Gold tables) | |
| Power BI workspace | `ws-retail-vinu` (Fabric trial) | Central India |
| Lakehouse and dataflow | `lh_retail_vinu`, `df_gold_vinu` | |
| Semantic model and report | `sm_retail_vinu` (Direct Lake), `rpt_retail_vinu` | |

## Source data and guide

- [Project brief](docs/project-3-brief.docx): requirements and the SQL DDL and inserts
- [Build guide](docs/build-guide.pdf): the overall plan from Azure resources to Power BI
- [Suggested project title](docs/suggested-project-title.docx): resume-style description

## Steps, in folder order

1. [Azure resources](01_azure-resources/README.md): resource group, SQL DB, ADLS Gen2, ADF, Databricks
2. [SQL source](02_sql-source/README.md): create and load the three source tables
3. [Bronze ingestion](03_bronze-ingestion/README.md): ADF copies SQL tables and the customers JSON into the lake
4. [Databricks connection](04_databricks-connection/README.md): secret scope and `00_config` notebook
5. [Silver transformation](05_silver-transformation/README.md): typed, deduplicated, joined Delta table
6. [Gold layer](06_gold-layer/README.md): sales, store, category and customer aggregates
7. [Orchestration](07_orchestration/README.md): ADF master pipeline and schedule trigger
8. [Power BI](08_power-bi/README.md): report on the Gold tables

## How it connects

Azure SQL DB + GitHub JSON → ADF → ADLS Gen2 Bronze → Databricks → Silver (Delta) → Gold (Delta) → Unity Catalog → Dataflow Gen2 → Lakehouse → semantic model → Power BI report

```mermaid
flowchart LR
    subgraph SRC["Sources"]
        SQL[("Azure SQL DB<br/>products, stores, transactions")]
        API["GitHub API<br/>customers.json"]
    end

    subgraph ADF["Azure Data Factory"]
        ING["pl_bronze_ingestion<br/>ForEach + Copy"]
        MASTER["pl_retail_master<br/>schedule trigger"]
    end

    subgraph LAKE["ADLS Gen2 · container retail"]
        BR["Bronze<br/>raw Parquet + JSON"]
        SI["Silver<br/>cleaned, joined Delta"]
        GO["Gold<br/>aggregates Delta"]
    end

    subgraph DBX["Azure Databricks · PySpark"]
        N1["01_bronze_to_silver"]
        N2["02_silver_to_gold"]
        N3["03_publish_gold<br/>Unity Catalog tables"]
    end

    KV["Key Vault<br/>secret scope retail-scope"]
    subgraph FAB["Power BI web service · ws-retail-vinu"]
        DF["df_gold_vinu<br/>Dataflow Gen2"]
        LH[("lh_retail_vinu<br/>Lakehouse")]
        SM["sm_retail_vinu<br/>Direct Lake model"]
        PBI["rpt_retail_vinu<br/>sales report"]
    end

    SQL --> ING
    API --> ING
    ING --> BR
    BR --> N1 --> SI
    SI --> N2 --> GO
    GO --> N3 --> DF --> LH --> SM --> PBI
    MASTER -. runs .-> ING
    MASTER -. runs .-> N1
    MASTER -. runs .-> N2
    KV -. storage key .-> DBX
```

## Expected values

| Check | Expected |
|---|---|
| SQL row counts | products 10, stores 5, transactions 30 |
| Bronze | 3 Parquet files and 1 JSON file |
| Silver | 30 rows, 101 units, 134,570.74 sales, 21 distinct customers |
| Gold store totals | Bangalore 42,186.91, Delhi 37,333.92, Chennai 29,284.99, Pune 24,072.92, Mumbai 1,692.00 (sum 134,570.74) |
| Power BI cards | 134,570.74 and 101 |

## Status and open items

- [x] Azure resources created
- [x] SQL source tables loaded and counted
- [x] Bronze ingestion pipeline run (4 files landed)
- [x] Databricks connected to ADLS
- [x] Silver table built and validated
- [x] Gold tables built and validated
- [x] ADF master pipeline run end to end; daily trigger created, then stopped
- [x] Power BI report built in the web service

**Notes:**
- The customers JSON shows `customer_id`, `first_name`, `last_name`, `email`, `phone`, `city`, `registration_date` (seen in the raw file, 18 December 2026); Silver drops `phone`.
- The workspace has the legacy Hive metastore disabled, so Silver and Gold are written and read by path. `03_publish_gold` copies the Gold tables into Unity Catalog for Power BI.
- Use the Raw GitHub URL in ADF, not the `blob` page.
- `transactions.customer_id` has no foreign key, so use a left join to customers.

## Keeping this README in sync

When a step is finished, tick its box above, set **Status** in that step's README, and add the resource names to the table.
