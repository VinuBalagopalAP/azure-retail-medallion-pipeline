# Bronze ingestion (ADF)

Land the raw data in `retail/bronze` with no transformation.

**Status:** done. Pipeline debugged, checked and published on 18 December 2026.

## Steps

- [x] Linked services: `ls_azuresql`, `ls_adls`, `ls_http_github` (use the **Raw** GitHub URL, not the `blob` page)
- [x] Datasets: `ds_sql_table`, `ds_parquet_bronze`, `ds_http_customers`, `ds_json_bronze`
- [x] Pipeline `pl_bronze_ingestion`: ForEach over a `tables` array parameter with one Copy activity, plus a customers Copy
- [x] Debug, check row counts (30 / 5 / 10, customers 50), publish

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

### f. Retest after recreating the database

After `retaildb-vinu` was recreated ([Step 2](../02_sql-source/README.md#recreating-the-database-18-december-2026)), `ls_azuresql` was opened and **Test connection** showed **Connection successful** with no changes to save. The edit form shows *Enter manually* as the account selection, with the server `sql-retail-vinu.database.windows.net`. ![](screenshots/48-ls-azuresql-retest.png)

## 2. Datasets

All four datasets are published. Two of them were then changed to match the build guide folders (see [below](#match-the-build-guide-folders)).

1. **Author** (pencil icon), **Datasets** menu, **New dataset**. ![](screenshots/18-new-dataset-menu.png)
2. Search `azure sql`, select **Azure SQL Database** (not Managed Instance), then **Continue**. ![](screenshots/19-new-dataset-azure-sql.png)
3. The same tile also appears when searching just `sql`, among several look-alikes. ![](screenshots/20-new-dataset-sql-search.png)
4. Name `ds_sql_table`, linked service `ls_azuresql`, table left unselected, **Import schema: None**, then **OK**. ![](screenshots/21-ds-sql-table-properties.png)
5. The dataset opens as an unpublished draft (**Publish all (1)**). ![](screenshots/22-ds-sql-table-created.png)
6. **Parameters** tab: add `table_name` (String, no default). ![](screenshots/23-ds-sql-table-parameter.png)
7. **Connection** tab: **Test connection** shows **Connection successful**. The table is not yet set. ![](screenshots/24-ds-sql-table-test-successful.png)
8. Tick **Enter manually** and use **Add dynamic content** to pick the `table_name` parameter. ![](screenshots/25-ds-sql-table-dynamic-content.png)
9. Watch which box gets it. Here `@dataset().table_name` landed in the **schema** box. The correct setting is schema `dbo` and table `@dataset().table_name`. ![](screenshots/26-ds-sql-table-wrong-box.png)
10. Fix: type `dbo` in the schema box, then add the same dynamic content in the table box. ![](screenshots/27-ds-sql-table-table-expression.png)
11. The table now reads `dbo` . `@dataset().table_name`. ![](screenshots/28-ds-sql-table-fixed.png)
12. **Preview data** asks for the parameter value; enter `products`. ![](screenshots/29-ds-sql-table-preview-parameter.png)
13. The preview returns the 10 product rows, so the parameterised dataset works. ![](screenshots/30-ds-sql-table-preview-products.png)

### `ds_parquet_bronze` (sink: Parquet in the lake)

1. **New dataset**, search `gen2`, select **Azure Data Lake Storage Gen2**, **Continue**. ![](screenshots/31-new-dataset-adls-gen2.png)
2. Format **Parquet**, **Continue**. ![](screenshots/32-new-dataset-parquet.png)
3. Name `ds_parquet_bronze`, linked service `ls_adls`, path left empty, **Import schema: None**, **OK**. ![](screenshots/33-ds-parquet-bronze-properties.png)
4. On **Connection**, set the path below (compression stays `snappy`). The expressions use a `table_name` parameter. ![](screenshots/34-ds-parquet-bronze-path.png)

   | Box | Value |
   |---|---|
   | File system | `retail` |
   | Directory | `bronze/@{dataset().table_name}` |
   | File name | `@{dataset().table_name}.parquet` |

### `ds_http_customers` (source: customers JSON)

1. **New dataset**, search `http`, select **HTTP**, **Continue**. ![](screenshots/35-new-dataset-http.png)
2. Format **JSON**, **Continue**. ![](screenshots/36-new-dataset-json.png)
3. Name `ds_http_customers`, linked service `ls_http_github`, **Import schema: None**. The **Relative URL** should be `customers%20(1).json`, the file linked in the project brief. The screenshot was taken before it was typed. ![](screenshots/37-ds-http-customers-properties.png)
4. Type the relative URL, then **OK**. ![](screenshots/38-ds-http-customers-relative-url.png)
5. The dataset is created and **Test connection** shows **Connection successful**. This tests the linked service's base URL, not that the file exists. **Preview data** was greyed out when this was taken. ![](screenshots/39-ds-http-customers-created.png)
6. Opening the raw URL in a browser returns the customer records, so the file exists. Fields seen: `customer_id`, `first_name`, `last_name`, `email`, `phone`, `city`, `registration_date`. ![](screenshots/40-customers-json-raw-url.png)

### `ds_json_bronze` (sink: customers JSON in the lake)

1. **New dataset**, search `gen2`, select **Azure Data Lake Storage Gen2**, **Continue**. ![](screenshots/41-new-dataset-json-sink.png)
2. Format **JSON**, **Continue**. ![](screenshots/42-new-dataset-json-format.png)
3. Name `ds_json_bronze`, linked service `ls_adls`, path `retail` / `bronze/customers` / `customers.json`, then **OK**. Set **Import schema** to **None**, because the file does not exist until the pipeline runs. All four datasets now show, with **Publish all (4)**. ![](screenshots/43-ds-json-bronze-created.png)

### Validate and publish the datasets

1. **Validate all**: no errors were found. ![](screenshots/44-datasets-validate-no-errors.png)
2. **Publish all** lists the four new datasets, then **Publish**. ![](screenshots/45-datasets-publish-pending.png)
3. "Deploying changes to the factory". ![](screenshots/46-datasets-publishing.png)
4. "Publishing completed, successfully published". ![](screenshots/47-datasets-published.png)

### Match the build guide folders

The first version wrote to `bronze/<table_name>/`, giving `products/` and `customers/`. The [build guide](../docs/build-guide.pdf) reads singular folders (`transaction`, `store`, `product`, `customer`), so two datasets were changed before any file was written. Step 4 under `ds_parquet_bronze` and step 3 under `ds_json_bronze` above show the old paths.

1. `ds_parquet_bronze`, **Parameters**: rename `table_name` to `folder_name` and add `file_name` (both String). ![](screenshots/49-ds-parquet-parameters.png)
2. **Connection** then shows "Parameter table_name was not found", because the path still refers to the old name. ![](screenshots/50-ds-parquet-old-path-error.png)
3. Directory, **Add dynamic content**: `@concat('bronze/', dataset().folder_name)`. ![](screenshots/51-ds-parquet-directory-expression.png)
4. File name: `@dataset().file_name`. ![](screenshots/52-ds-parquet-filename-expression.png)
5. Both expressions in place, and the error is gone. ![](screenshots/53-ds-parquet-path-updated.png)
6. `ds_json_bronze` before the change: directory `bronze/customers`. ![](screenshots/54-ds-json-path-before.png)
7. Changed to `bronze/customer`. ![](screenshots/55-ds-json-path-updated.png)
8. **Validate all**: no errors. ![](screenshots/56-ds-folders-validate-no-errors.png)
9. **Publish all** lists the two edited datasets. ![](screenshots/57-ds-folders-publish-pending.png)
10. Publishing. ![](screenshots/58-ds-folders-publishing.png)
11. "Publishing completed, successfully published". ![](screenshots/59-ds-folders-published.png)

## 3. Pipeline `pl_bronze_ingestion`

A ForEach over the three SQL tables, plus a separate copy for the customers JSON. The two run in parallel.

### a. Create the pipeline and parameter

1. **Author**, **Pipelines**, **New pipeline**. ![](screenshots/60-new-pipeline-menu.png)
2. Rename `pipeline1` to `pl_bronze_ingestion`. ![](screenshots/61-pipeline-rename.png)
3. **Parameters** tab: add `tables`, type **Array**, with this default value. ![](screenshots/62-pipeline-tables-parameter.png)

   ```json
   [{"table":"transactions","folder":"transaction"},
    {"table":"stores","folder":"store"},
    {"table":"products","folder":"product"}]
   ```

### b. ForEach with one Copy activity

1. Search `for` and drag **ForEach** onto the canvas. ![](screenshots/63-foreach-added.png)
2. **Settings**, **Items**: `@pipeline().parameters.tables`. **Sequential** stays unticked. ![](screenshots/64-foreach-items.png)
3. Open the ForEach (pencil icon) and drag **Copy data** inside it. ![](screenshots/65-copy-inside-foreach.png)
4. Rename it `copy_table`. ![](screenshots/66-copy-table-renamed.png)
5. **Source**: dataset `ds_sql_table`. ![](screenshots/67-copy-table-source-dataset.png)
6. Watch where the value goes. Here `table_name = @item().table` was typed into the **Query** box, which would be sent to SQL as a query. ![](screenshots/68-copy-table-query-mistake.png)
7. Fix: set **Use query** back to **Table**, and enter only `@item().table` in the `table_name` **Value** box. ![](screenshots/69-copy-table-source-fixed.png)
8. **Sink**: dataset `ds_parquet_bronze`. ![](screenshots/70-copy-table-sink.png)

   | Property | Value |
   |---|---|
   | `folder_name` | `@item().folder` |
   | `file_name` | `@concat(item().table, '.parquet')` |

### c. `copy_customers`

1. Back on the main canvas, add a second **Copy data** beside the ForEach, not connected to it. **Source**: `ds_http_customers`, request method **GET**. ![](screenshots/71-copy-customers-source.png)
2. **General**: name it `copy_customers`. ![](screenshots/72-copy-customers-general.png)
3. **Sink**: dataset `ds_json_bronze`. ![](screenshots/73-copy-customers-sink-dataset.png)
4. **File pattern**: **Array of objects**, so the file stays valid JSON. ![](screenshots/74-copy-customers-file-pattern.png)
5. **Validate**: no errors were found. ![](screenshots/75-pipeline-validated.png)

### d. Debug

1. **Debug**, keep the default `tables` value, **OK**. ![](screenshots/76-debug-parameters.png)
2. Five activity runs are queued. ![](screenshots/77-debug-queued.png)
3. All five **Succeeded**. ![](screenshots/78-debug-succeeded.png)

Row counts from each copy's **Details** (glasses icon):

| Copy | Rows read and written | Screenshot |
|---|---|---|
| products | 10 | ![](screenshots/79-details-products.png) |
| transactions | 30 | ![](screenshots/80-details-transactions.png) |
| stores | 5 | ![](screenshots/81-details-stores.png) |
| customers | 50 | ![](screenshots/82-details-customers.png) |

The customers file has 50 records. The expected 21 distinct customers in Silver counts only those who appear in transactions.

### e. Check the lake

1. `storageretailvinu`, container `retail`, `bronze`: four folders. ![](screenshots/83-bronze-four-folders.png)
2. `customer/customers.json`. ![](screenshots/84-bronze-customer-file.png)
3. Its content is a JSON array starting at customer 101. ![](screenshots/85-customers-json-content.png)
4. `product/products.parquet`. ![](screenshots/86-bronze-product-file.png)
5. `store/stores.parquet`. ![](screenshots/87-bronze-store-file.png)
6. `transaction/transactions.parquet`. ![](screenshots/88-bronze-transaction-file.png)

### f. Publish

1. **Publish all** lists the new pipeline, then **Publish**. ![](screenshots/89-pipeline-publish-pending.png)
2. "Publishing completed, successfully published". ![](screenshots/90-pipeline-published.png)

A copy of the source file is kept in this folder as [`customers.json`](customers.json) (50 sample records), in case the original URL changes. The pipeline still reads it from GitHub.

## Check

Output, 3 Parquet files and 1 JSON file (verified 18 December 2026):

```
retail/bronze/transaction/transactions.parquet
retail/bronze/store/stores.parquet
retail/bronze/product/products.parquet
retail/bronze/customer/customers.json
```

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
