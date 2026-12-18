# Silver transformation

Notebook [`01_bronze_to_silver`](01_bronze_to_silver.py): clean each dataset and join them into one Delta table.

**Status:** done. Run on `cluster-retail-vinu` and checked on 18 December 2026.

## Steps

- [x] Cast types, trim text, drop null keys, drop duplicates, filter `quantity > 0`
- [x] Read customers with `multiline=true` and check `printSchema()`
- [x] Orphan check: transactions with no matching customer (left-anti join); left join for customers
- [x] Join to one table, `total_amount = quantity x price`, write Delta to `silver/retail_transactions`

## Walkthrough

Import `01_bronze_to_silver.py` into the Workspace folder `retail-pipeline`, next to `00_config`, attach `cluster-retail-vinu` and run it.

1. `%run ./00_config` sets the storage key and paths, and lists the four Bronze folders. ![](screenshots/01-config-run.png)
2. Read Bronze: transactions 30, products 10, stores 5, each with its schema. `price` arrives as `decimal(10,2)` and is cast to double in the next cell. ![](screenshots/02-read-bronze-schemas.png)
3. Clean transactions, products and stores. ![](screenshots/03-clean-datasets.png)
4. Clean customers. The field names match the guide; `phone` is not carried to Silver. ![](screenshots/04-clean-customers.png)
5. Orphan check: **0** transactions without a matching customer. ![](screenshots/05-orphan-check.png)
6. Join into one table (30 rows). ![](screenshots/06-join-silver.png)
7. Write the Delta folder. ![](screenshots/07-write-delta.png)
8. Read it back and check the totals. ![](screenshots/08-silver-check.png)

## Problem met: Hive metastore disabled

The first run also tried to register the table as `hive_metastore.retail.silver_retail_transactions`, as the build guide does with `retail`. It failed with `UC_HIVE_METASTORE_DISABLED_EXCEPTION`: legacy access is turned off in this workspace. The Delta write had already succeeded.

Fix: remove the two `spark.sql` statements and run the cell again. No table is registered; Gold reads Silver by path. The heading in screenshot 7 still says "register the table"; the notebook in this repo has the corrected heading.

## Check

Verified on 18 December 2026: 30 rows, 101 units, 134,570.74 total sales, 21 distinct customers.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
