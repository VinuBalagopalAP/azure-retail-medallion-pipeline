# Power BI report

Report on the Gold tables, built in the **Power BI web service**, opened from the Fabric portal at <https://app.fabric.microsoft.com/home?experience=power-bi>. There is no Power BI Desktop in this project.

**Status:** not started

## Steps

- [ ] Open the Fabric portal's Power BI experience, sign in, and pick or create a workspace
- [ ] Bring in the Gold tables. Preferred: a dataflow (Dataflow Gen2 or Power Query Online) using the Azure Databricks connector (server hostname and HTTP path from the cluster), import mode. Fallback: export the Gold tables from Databricks as CSV and upload them. Which route works depends on the Power BI licence, so confirm it when this step starts
- [ ] Build the report in the browser editor: cards, sales trend line, store bar, category donut, top products table, slicers
- [ ] Measures: Total Sales, Total Units, Transactions, Avg Order Value = `DIVIDE([Total Sales],[Transactions])`
- [ ] Reports saved in a workspace are already published, so share the workspace or report link if needed

## Check

Expected: cards show 134,570.74 and 101. If the data comes from a dataflow, the Databricks cluster must be running when you refresh it.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
