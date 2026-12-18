# Power BI report

Report on the Gold tables, built in the **Power BI web service**, opened from the Fabric portal at <https://app.fabric.microsoft.com/home?experience=power-bi>. There is no Power BI Desktop in this project.

**Status:** in progress. Gold tables published to Unity Catalog, Databricks and Lakehouse connections set up, dataflow ready to run (18 December 2026).

## Steps

- [x] Create the workspace `ws-retail-vinu` on the Fabric trial capacity
- [x] Publish the Gold tables to `dbw_retail_vinu.retail` with [`03_publish_gold`](03_publish_gold.py)
- [x] Create the Lakehouse `lh_retail_vinu` and the Dataflow Gen2 `df_gold_vinu`
- [ ] Load the four tables into the Lakehouse with the Azure Databricks connector
- [ ] Create the semantic model on the Lakehouse tables (Direct Lake)
- [ ] Build the report in the browser editor: cards, sales trend line, store bar, category donut, top products table, slicers
- [ ] Measures: Total Sales, Total Units, Transactions, Avg Order Value = `DIVIDE([Total Sales],[Transactions])`
- [ ] Reports saved in a workspace are already published, so share the workspace or report link if needed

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

## Check

| Table | Rows |
|---|---|
| `sales_summary` | 30 |
| `store_performance` | 5 |
| `category_performance` | 4 |
| `customer_spend` | 21 |

Expected in the report: cards show 134,570.74 and 101. If the data comes from a dataflow, the Databricks cluster must be running when you refresh it.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
