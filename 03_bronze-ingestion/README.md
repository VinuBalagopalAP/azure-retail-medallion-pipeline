# Bronze ingestion (ADF)

Land the raw data in `retail/bronze` with no transformation.

**Status:** in progress. Linked services done and published; datasets and pipeline next.

## Steps

- [x] Linked services: `ls_azuresql`, `ls_adls`, `ls_http_github` (use the **Raw** GitHub URL, not the `blob` page)
- [ ] Datasets: `ds_sql_table`, `ds_parquet_bronze`, `ds_http_customers`, `ds_json_bronze`
- [ ] Pipeline `pl_bronze_ingestion`: ForEach over a `tables` array parameter with one Copy activity, plus a customers Copy
- [ ] Debug, check row counts (30 / 5 / 10), publish

## 1. Linked services

### a. Open Data Factory Studio

1. Azure portal, resource group `rg-retail-vinu`, open `adf-retail-vinu` (Data factory V2, Central India, Succeeded) and click **Launch studio**. ![](screenshots/01-adf-portal-launch-studio.png)
2. ADF Studio home opens. ![](screenshots/02-adf-studio-home.png)
3. Left menu **Manage** (toolbox icon), then **Connections > Linked services**. The list is empty. ![](screenshots/03-manage-linked-services-empty.png)

### b. `ls_azuresql` (source: Azure SQL Database)

1. **+ New**, search `sql`. Pick the **Azure SQL Database** tile (middle of the second row). The look-alikes next to it are PostgreSQL and SQL Managed Instance, which are the wrong connectors. ![](screenshots/04-sql-connector-picker.png)
2. Fill in the form. ![](screenshots/05-ls-azuresql-form-top.png)

   | Field | Value |
   |---|---|
   | Name | `ls_azuresql` |
   | Connect via integration runtime | AutoResolveIntegrationRuntime |
   | Version | 2.0 |
   | Account selection method | From Azure subscription |
   | Server name | `sql-retail-vinu` |
   | Database name | `retaildb-vinu` |
   | Authentication type | SQL authentication |
   | User name | `vinuadmin` |
   | Password | the SQL admin password (not stored in this repo) |

3. Scroll down: Always encrypted off, Encryption Mandatory, Trust server certificate off (defaults). ![](screenshots/06-ls-azuresql-form-bottom.png)
4. **Test connection** shows **Connection successful**, then **Create**. ![](screenshots/07-ls-azuresql-test-connection-successful.png)
5. Toast "Successfully created ls_azuresql", and it appears in the list. ![](screenshots/08-ls-azuresql-created.png)

### c. `ls_adls` (sink: ADLS Gen2)

1. **+ New**, search `Azure Data Lake Storage Gen2`. ![](screenshots/09-adls-connector-search.png)
2. Select the tile and **Continue**. ![](screenshots/10-adls-connector-selected.png)
3. Name `ls_adls`, authentication **Account key**, From Azure subscription, storage account `storageretailvinu`. Test connection to the linked service shows **Connection successful**, then **Create**. ![](screenshots/11-ls-adls-form-test-successful.png)
4. The list now has two linked services. ![](screenshots/12-linked-services-two.png)

### d. `ls_http_github` (customers JSON from GitHub)

1. **+ New**, search `http`, select the **HTTP** tile. ![](screenshots/13-http-connector-picker.png)
2. Settings: name `ls_http_github`, AutoResolveIntegrationRuntime, base URL `https://raw.githubusercontent.com/teena-akumenbyq/DE_Batch_4/main/`, server certificate validation Enable, authentication **Anonymous**. **Test connection** gave Connection successful.
3. Unlike the other two, this one is only a draft after Create (grey dot, toast "Will be created when publishing", **Publish all (1)**). ![](screenshots/14-linked-services-three-unpublished.png)

### e. Validate and publish

1. **Validate all**: "Your factory has been validated. No errors were found." ![](screenshots/15-validate-all-no-errors.png)
2. **Publish all**, then **Publish**: "Publishing, deploying changes to the factory". ![](screenshots/16-publishing.png)
3. "Publishing completed, successfully published". Publish all is greyed out and the grey dot is gone. ![](screenshots/17-publishing-completed.png)

## Check

Expected output: 3 Parquet files (`transaction`, `store`, `product`) and `customers.json`.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
