# Power BI report

Report on the Gold tables.

**Status:** not started

## Steps

- [ ] Connect with Get Data, Azure Databricks (server hostname and HTTP path), Import mode
- [ ] Cards, sales trend line, store bar, category donut, top products table, slicers
- [ ] Measures: Total Sales, Total Units, Transactions, Avg Order Value = `DIVIDE([Total Sales],[Transactions])`
- [ ] Publish to a Power BI Service workspace

## Check

Expected: cards show 134,570.74 and 101. The Databricks cluster must be running when you refresh.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
