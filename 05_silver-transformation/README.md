# Silver transformation

Notebook `01_bronze_to_silver`: clean each dataset and join them into one Delta table.

**Status:** not started

## Steps

- [ ] Cast types, trim text, drop null keys, drop duplicates, filter `quantity > 0`
- [ ] Read customers with `multiline=true`; run `printSchema()` first, the column names in the guide are assumptions
- [ ] Orphan check: transactions with no matching customer (left-anti join); use a left join for customers
- [ ] Join to one table, `total_amount = quantity x price`, write Delta to `silver/retail_transactions`

## Check

Expected: 30 rows, 101 units, 134,570.74 total sales, 21 distinct customers.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
