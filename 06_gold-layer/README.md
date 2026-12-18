# Gold layer

Notebook [`02_silver_to_gold`](02_silver_to_gold.py): business aggregates for Power BI, built from `silver/retail_transactions`.

**Status:** done. Run on `cluster-retail-vinu` and checked on 18 December 2026.

## Steps

- [x] `sales_summary` (date x product x store): quantity, sales, transaction count, average value
- [x] `store_performance`, `category_performance`, `customer_spend`
- [x] Write each as a Delta table under `gold/`
- [x] Read the four tables back and check the totals

The tables are written by path and are not registered. The build guide registers them as `retail.gold_*`; see the [Silver note](../05_silver-transformation/README.md#problem-met-hive-metastore-disabled) for why that does not work here.

## Walkthrough

Import `02_silver_to_gold.py` into the Workspace folder `retail-pipeline`, next to `00_config`, attach `cluster-retail-vinu` and run all.

1. `%run ./00_config` sets the storage key and paths. ![](screenshots/01-config-run.png)
2. Read Silver: 30 rows. ![](screenshots/02-read-silver.png)
3. Sales summary: 30 rows, one per date, product and store. ![](screenshots/03-sales-summary.png)
4. Store performance: 5 stores. Tech World Outlet has the highest sales; Downtown Mini Store sells the most units (35). ![](screenshots/04-store-performance.png)
5. Category performance: 4 categories. Electronics is 99,780.74 of the sales. ![](screenshots/05-category-performance.png)
6. Customer spend: 21 customers. ![](screenshots/06-customer-spend.png)
7. Write the four Delta folders. ![](screenshots/07-write-delta.png)
8. Read them back and check the totals. ![](screenshots/08-gold-check.png)

## Check

Verified on 18 December 2026:

| Table | Rows | Total sales |
|---|---|---|
| `sales_summary` | 30 | 134,570.74 |
| `store_performance` | 5 | 134,570.74 |
| `category_performance` | 4 | 134,570.74 |
| `customer_spend` | 21 | 134,570.74 |

Store totals match the build guide: Tech World Outlet 42,186.91, High Street Store 37,333.92, Mega Plaza 29,284.99, Downtown Mini Store 24,072.92, City Mall Store 1,692.00.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
