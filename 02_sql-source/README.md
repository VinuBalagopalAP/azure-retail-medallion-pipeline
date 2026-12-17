# SQL source tables

Load the three source tables into Azure SQL DB. Order matters: `products`, `stores`, then `transactions` (it has foreign keys to both).

**Status:** not started

## Steps

- [ ] Run the DDL and inserts from [the brief](../docs/project-3-brief.docx), saved here as `.sql` files
- [ ] Verify row counts: products 10, stores 5, transactions 30

## Check

Expected: `SELECT COUNT(*)` returns 10, 5 and 30.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
