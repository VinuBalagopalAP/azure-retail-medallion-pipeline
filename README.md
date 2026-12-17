# Project 3: Azure Retail Medallion Pipeline

End-to-end retail data pipeline on Azure: **ADF + ADLS Gen2 + Databricks + Power BI**, built with the Bronze → Silver → Gold (medallion) architecture.

## Folder structure

```
azure-retail-medallion-pipeline/
├── README.md
├── docs/
│   ├── project-3-brief.docx          # brief: requirements, SQL DDL and inserts
│   ├── build-guide.pdf               # 7-page step-by-step build guide
│   └── suggested-project-title.docx  # resume-style title and description
├── sql/            # source table DDL and inserts (to add)
├── adf/            # ADF pipeline, dataset and linked service exports (to add)
└── notebooks/      # 00_config, 01_bronze_to_silver, 02_silver_to_gold (to add)
```

## Business requirement

Build a pipeline for a retail client with data from multiple sources, landed in a data lake.

- **Azure SQL DB:** `products` (10 rows), `stores` (5 rows), `transactions` (30 rows)
- **API (GitHub JSON):** customers (`DE_Batch_4/customers (1).json`)

## Architecture

```
Azure SQL DB (transactions, stores, products) ─┐
                                               ├─ ADF ─► ADLS Gen2 Bronze (raw)
GitHub API (customers JSON) ───────────────────┘              │
                                                              ▼  Databricks (PySpark)
                                                         Silver (cleaned, joined Delta)
                                                              │
                                                              ▼
                                                         Gold (aggregates) ─► Power BI
```

ADLS layout: container `retail` with directories `bronze/`, `silver/`, `gold/`.

Bronze files:
```
bronze/transaction/transactions.parquet
bronze/store/stores.parquet
bronze/product/products.parquet
bronze/customer/customers.json
```

## Build phases (from the guide)

| Phase | What | Key items |
|---|---|---|
| 0 | Azure resources | Resource group, Azure SQL DB `retaildb`, ADLS Gen2 (hierarchical namespace), ADF, Databricks, Power BI Desktop |
| 1 | Bronze (ADF) | Linked services `ls_azuresql`, `ls_adls`, `ls_http_github`. Pipeline `pl_bronze_ingestion`, either 4 Copy activities or ForEach (array parameter `tables`) plus a customers Copy |
| 2 | Connect Databricks | Key Vault-backed secret scope `retail-scope`. Notebook `00_config` sets the `abfss://` paths |
| 3–4 | Silver | Notebook `01_bronze_to_silver`: cast types, trim, dedupe, drop nulls, filter `quantity > 0`, orphan check, join, `total_amount = quantity × price`, write Delta |
| 5 | Gold | Notebook `02_silver_to_gold`: `sales_summary` (date × product × store), `store_performance`, `category_performance`, `customer_spend` |
| 6 | Orchestrate | `ls_databricks`, Copy → `nb_silver` → `nb_gold`, daily schedule trigger |
| 7 | Power BI | Connect to Databricks (Import mode), cards, trend line, store and category visuals, slicers, DAX measures |
| 8 | Checklist | Validate against the expected numbers below |

## Expected validation values

| Check | Expected |
|---|---|
| SQL row counts | products 10, stores 5, transactions 30 |
| Bronze | 3 Parquet files and 1 JSON file |
| Silver rows | 30 |
| Silver units / sales | 101 / 134,570.74 |
| Silver distinct customers | 21 |

Gold store totals (sum = 134,570.74):

| Store | Location | Sales |
|---|---|---|
| Tech World Outlet | Bangalore | 42,186.91 |
| High Street Store | Delhi | 37,333.92 |
| Mega Plaza | Chennai | 29,284.99 |
| Downtown Mini Store | Pune | 24,072.92 |
| City Mall Store | Mumbai | 1,692.00 |

## Gotchas

1. **Customer JSON schema is unverified.** The guide's column names (`first_name`, `email`, `city`, `registration_date`) are assumptions. Run `printSchema()` first.
2. **Use the Raw URL.** The `github.com/.../blob/...` link returns HTML. Use the `raw.githubusercontent.com` URL as the ADF Relative URL.
3. **JSON needs `multiline=true`** when read in Spark, otherwise you get only `_corrupt_record`.
4. **Orphan customers.** `transactions.customer_id` (101–130) has no FK. Use a left join on customers so sales aren't dropped.
5. **Avg order value.** Use `DIVIDE([Total Sales],[Transactions])` in Power BI, not an average of the `average_transaction_value` column.
6. **Unity Catalog.** Creating tables on `abfss://` paths needs an external location first.
7. **Cast `price` to double** to avoid Parquet decimal errors.
8. **ADF to SQL** needs "Allow Azure services" enabled on the SQL server firewall.
9. **Power BI refresh** fails if the Databricks cluster is terminated.
10. **Power BI Desktop is Windows-only.**

## Related work in this workspace

- `../adf/`: ADF practice activities (8) and a planned reconciliation project
- `../databricks/`: Databricks activities on secure storage access
- `../pyspark/`: PySpark practice (untracked)

## Possible next steps

- Incremental loads (watermark on `transaction_date` or Delta `MERGE`)
- Service Principal or Key Vault auth instead of an account key
- Unity Catalog governance
- Turn the guide's code into runnable notebooks: `00_config`, `01_bronze_to_silver`, `02_silver_to_gold`
