# Bronze ingestion (ADF)

Land the raw data in `retail/bronze` with no transformation.

**Status:** not started

## Steps

- [ ] Linked services: `ls_azuresql`, `ls_adls`, `ls_http_github` (use the **Raw** GitHub URL, not the `blob` page)
- [ ] Datasets: `ds_sql_table`, `ds_parquet_bronze`, `ds_http_customers`, `ds_json_bronze`
- [ ] Pipeline `pl_bronze_ingestion`: ForEach over a `tables` array parameter with one Copy activity, plus a customers Copy
- [ ] Debug, check row counts (30 / 5 / 10), publish

## Check

Expected output: 3 Parquet files (`transaction`, `store`, `product`) and `customers.json`.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
