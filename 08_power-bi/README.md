# Power BI report

Report on the Gold tables, built in the **Power BI web service**, opened from the Fabric portal at <https://app.fabric.microsoft.com/home?experience=power-bi>. There is no Power BI Desktop in this project.

**Status:** complete (18 December 2026). The report `rpt_retail_vinu` is saved in `ws-retail-vinu`, built on the semantic model `sm_retail_vinu`.

## Steps

- [x] Create the workspace `ws-retail-vinu` on the Fabric trial capacity
- [x] Publish the Gold tables to `dbw_retail_vinu.retail` with [`03_publish_gold`](03_publish_gold.py)
- [x] Create the Lakehouse `lh_retail_vinu` and the Dataflow Gen2 `df_gold_vinu`
- [x] Load the four tables into the Lakehouse with the Azure Databricks connector
- [x] Create the semantic model on the Lakehouse tables (Direct Lake)
- [x] Build the report in the browser editor: cards, sales trend line, store bar, category donut, top products table, slicers
- [x] Measures: Total Sales, Total Units, Transactions, Avg Order Value = `DIVIDE([Total Sales],[Transactions])`
- [x] Reports saved in a workspace are already published, so share the workspace or report link if needed

## Walkthrough

### Workspace

In **Workspaces > New workspace**, set the name `ws-retail-vinu`, description `Azure retail medallion pipeline report`, type **Fabric Trial** (capacity in Central India) and the small semantic model storage format. A Power BI Pro workspace cannot run Dataflow Gen2.

1. The empty workspace. ![](screenshots/01-workspace-created.png)

### Gold tables in Unity Catalog

The Gold tables are Delta folders, and the legacy Hive metastore is disabled, so they are copied into Unity Catalog for the connector to list.

2. The workspace has its own catalog, `dbw_retail_vinu`. ![](screenshots/02-catalog-list.png)
3. Create `03_publish_gold` in the Workspace folder `retail-pipeline`, attach `cluster-retail-vinu` and run all. `00_config` lists Bronze, then the four tables are written. ![](screenshots/03-publish-run.png)
4. The totals match Silver: 134,570.74 sales and 101 units. ![](screenshots/04-totals-check.png)
5. Add the notebook title and section headings. ![](screenshots/05-titles-top.png)
6. The **Check** heading above the totals query. ![](screenshots/06-titles-check.png)

Before running:

- A new notebook may attach to **Serverless**. Choose the cluster instead, because `00_config` sets the storage key in the Spark configuration.
- Code pasted from a terminal can carry extra leading spaces, which Python rejects. Remove them with Shift+Tab.

The catalog tables are copies. After a pipeline run, run `03_publish_gold` again before refreshing the report.

### Lakehouse and dataflow

The dataflow copies the catalog tables into a Lakehouse, and the report's semantic model is built on those.

7. **New item > Lakehouse**, name `lh_retail_vinu`. ![](screenshots/07-new-lakehouse.png)
8. In the Lakehouse, **Get data > New Dataflow Gen2**. ![](screenshots/08-get-data-dataflow.png)
9. Name it `df_gold_vinu`. ![](screenshots/09-dataflow-name.png)
10. In the dataflow, open **Get data**. ![](screenshots/10-choose-data-source.png)
11. Search for and select **Azure Databricks**. ![](screenshots/11-search-databricks.png)
12. Copy **Server hostname** and **HTTP path** from the cluster under **Advanced > JDBC/ODBC**. ![](screenshots/12-cluster-jdbc-odbc.png)
13. Paste both into the connection form. The default authentication kind is **Databricks Client Credentials**; change it to a personal access token, and shorten the connection name to `conn_databricks_vinu`. ![](screenshots/13-connection-settings.png)
14. In Databricks, **Settings > Developer > Access tokens**, generate `powerbi-vinu` for 7 days with the **BI Tools** scope. ![](screenshots/14-generate-token.png)
15. The new token is listed next to the one ADF uses. It expires on 25 December 2026. ![](screenshots/15-token-listed.png)

16. Paste the token and click **Next**. ![](screenshots/16-token-entered.png)
17. Tick the four tables under `dbw_retail_vinu > retail` and click **Create**. ![](screenshots/17-select-tables.png)
18. The queries load, but the Lakehouse destination needs credentials. Click **Configure connection**. ![](screenshots/18-destination-needs-credentials.png)
19. An existing connection from the shared account is preselected (name hidden). Do not use it. ![](screenshots/19-existing-lakehouse-connection.png)
20. Create `conn_lakehouse_vinu` with an organizational account. ![](screenshots/20-new-lakehouse-connection.png)
21. The warnings clear and the default destination is `lh_retail_vinu`. Click **Save & run** with the cluster running. ![](screenshots/21-ready-to-run.png)
22. The run starts. ![](screenshots/22-run-started.png)
23. **Recent runs** shows the on-demand run, started at 3:27 PM, in progress. ![](screenshots/23-run-details-in-progress.png)
24. The run list. Refresh it until the status changes to succeeded. ![](screenshots/24-recent-runs-in-progress.png)
25. The run succeeded in 32 seconds, with a listed start time of 3:30 PM. ![](screenshots/25-run-succeeded.png)
26. All four writes to the Lakehouse succeeded. ![](screenshots/26-run-activities-succeeded.png)
27. The four tables are listed in `lh_retail_vinu` under **Tables > dbo**. ![](screenshots/27-lakehouse-tables.png)
28. `category_performance`: 4 rows, adding up to 134,570.74 sales and 101 units. ![](screenshots/28-preview-category-performance.png)
29. `customer_spend`: 21 rows. ![](screenshots/29-preview-customer-spend.png)
30. `store_performance`: 5 rows, with the expected store totals. ![](screenshots/30-preview-store-performance.png)
31. `sales_summary`: 30 rows. ![](screenshots/31-preview-sales-summary.png)

### Semantic model

32. In the Lakehouse, **New semantic model**: name `sm_retail_vinu`, workspace `ws-retail-vinu`, all four `dbo` tables. It uses Direct Lake. ![](screenshots/32-new-semantic-model.png)
33. The model opens with the four tables and no relationships. ![](screenshots/33-semantic-model-view.png)
34. Select `sales_summary`, add a **New measure** and enter `Total Sales`. ![](screenshots/34-measure-total-sales.png)
35. All four measures are in `sales_summary`: `Total Sales`, `Total Units`, `Transactions` and `Avg Order Value`. The crossed-eye icons show the table is hidden at this point; unhide it before building the report. ![](screenshots/35-four-measures.png)
36. `sales_summary` is unhidden, ready for the report. ![](screenshots/36-table-unhidden.png)

```dax
Total Sales = SUM(sales_summary[total_sales_amount])
Total Units = SUM(sales_summary[total_quantity_sold])
Transactions = SUM(sales_summary[number_of_transactions])
Avg Order Value = DIVIDE([Total Sales], [Transactions])
```

### Report

37. From the semantic model, **File > Create new report**. ![](screenshots/37-create-new-report.png)
38. The finished page: four cards, sales by date, category and store, the product table and two slicers. Totals are 134,570.74 sales (shown as 134.57K), 101 units, 30 transactions and an average order value of about 4,485.69 (shown as 4.49K). ![](screenshots/38-finished-report.png)
39. A theme is applied and the report is saved as `rpt_retail_vinu`. ![](screenshots/39-report-saved-themed.png)

### Report file

[`rpt_retail_vinu.pbix`](rpt_retail_vinu.pbix) was downloaded from the service. It holds the report layout and theme (Frontier), not the data: it connects live to `sm_retail_vinu` in `ws-retail-vinu`, so it needs access to that workspace to show values.

## Check

| Table | Rows |
|---|---|
| `sales_summary` | 30 |
| `store_performance` | 5 |
| `category_performance` | 4 |
| `customer_spend` | 21 |

Expected in the report: cards show 134,570.74 and 101. If the data comes from a dataflow, the Databricks cluster must be running when you refresh it.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
