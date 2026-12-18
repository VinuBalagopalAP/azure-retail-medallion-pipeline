# Orchestration (ADF)

Run the whole flow from one ADF pipeline.

**Status:** done. Master pipeline run end to end with Debug and published on 18 December 2026. The daily trigger was created and then stopped.

## Steps

- [x] Linked service `ls_databricks`
- [x] Master pipeline: `run_bronze`, then Notebook `nb_silver`, then Notebook `nb_gold` (on-success arrows)
- [x] Debug, publish, add a daily schedule trigger

## Walkthrough

### a. Databricks access token

ADF needs a token to run the notebooks. The cluster is in Dedicated mode, so ADF must run as the user it is assigned to.

1. The notebooks ADF will run are in the Workspace folder `retail-pipeline`. Open the avatar menu and pick **Settings**. ![](screenshots/01-workspace-settings-menu.png)
2. **Developer**, then **Access tokens > Manage**. ![](screenshots/02-developer-settings.png)
3. No tokens yet. Click **Generate new token**. ![](screenshots/03-access-tokens-empty.png)
4. Name `adf-retail-vinu`, lifetime 30 days, scope **Other APIs** > `all-apis`, then **Generate**. ![](screenshots/04-generate-token-scope.png)
5. The token is shown once. Copy it for the `ls_databricks` linked service; it is not stored in this repo. ![](screenshots/05-token-created.png)
6. **Done** returns to the list, which shows `adf-retail-vinu` with its expiry date. A token that has been exposed (for example in a screenshot) should be deleted here and replaced. ![](screenshots/06-token-listed.png)

### b. Linked service `ls_databricks`

1. ADF Studio, **Manage > Linked services > + New**, **Compute** tab, **Azure Databricks**, **Continue**. ![](screenshots/07-databricks-connector-picker.png)
2. Fill in the form, **Test connection** shows **Connection successful**, then **Create**. ![](screenshots/08-ls-databricks-test-successful.png)

   | Field | Value |
   |---|---|
   | Name | `ls_databricks` |
   | Connect via integration runtime | AutoResolveIntegrationRuntime |
   | Databricks workspace | `dbw-retail-vinu` |
   | Select cluster | Existing interactive cluster (the default is New job cluster) |
   | Authentication type | Access Token |
   | Cluster | `cluster-retail-vinu` |

### c. Master pipeline `pl_retail_master`

1. **Author > Pipelines > New pipeline**, named `pl_retail_master`. The properties panel still showed `pipeline1` when this was taken. ![](screenshots/09-master-pipeline-new.png)
2. Search `execute`, drag in **Execute Pipeline** and name it `run_bronze`. ![](screenshots/10-run-bronze-added.png)
3. **Settings**: invoked pipeline `pl_bronze_ingestion`, **Wait on completion** ticked so Silver starts only after Bronze finishes. The `tables` value was left empty here, which failed on the first run ([see below](#problem-met-tables-arrived-as-text)). ![](screenshots/11-run-bronze-settings.png)
4. Expand **Databricks**, drag **Notebook** onto the canvas and name it `nb_silver`. ![](screenshots/12-nb-silver-added.png)
5. **Azure Databricks** tab: linked service `ls_databricks`; **Test connection** shows **Connection successful**. ![](screenshots/13-nb-silver-linked-service.png)
6. **Settings** tab, **Browse**: `Users` > your user > `retail-pipeline` > `01_bronze_to_silver`, **OK**. ![](screenshots/14-nb-silver-browse.png)
7. The notebook path is filled in. ![](screenshots/15-nb-silver-notebook-path.png)

### d. `nb_gold` and the arrows

1. Add a second **Notebook**, `nb_gold`, and **Browse** to `02_silver_to_gold`. ![](screenshots/16-nb-gold-browse.png)
2. The activity on the canvas. ![](screenshots/17-nb-gold-added.png)
3. Linked service `ls_databricks`, connection successful. ![](screenshots/18-nb-gold-linked-service.png)
4. Notebook path filled in. ![](screenshots/19-nb-gold-notebook-path.png)
5. Drag the green **On success** ticks: `run_bronze` to `nb_silver` to `nb_gold`. ![](screenshots/20-arrows-connected.png)
6. **Validate**: no errors were found. ![](screenshots/21-master-validated.png)

### e. Debug

1. **Debug** starts with `run_bronze`. ![](screenshots/22-debug-first-run.png)

#### Problem met: `tables` arrived as text

`run_bronze` failed in the child pipeline's ForEach: `@pipeline().parameters.tables` was of type `String`, and it must be an array. The value had been left empty in **Execute Pipeline**, expecting the child's default to apply. ![](screenshots/23-debug-tables-error.png)

Fix: **Settings**, `tables` **Value**, **Add dynamic content**, and pass the list as a real array. ![](screenshots/24-tables-expression.png)

```
@json('[{"table":"transactions","folder":"transaction"},{"table":"stores","folder":"store"},{"table":"products","folder":"product"}]')
```

The value is set. ![](screenshots/25-tables-value-set.png)

#### Second run

1. **Debug** again. ![](screenshots/26-debug-rerun.png)
2. `run_bronze` succeeds and `nb_silver` starts. ![](screenshots/27-bronze-succeeded.png)
3. `nb_silver` succeeds and `nb_gold` starts. ![](screenshots/28-silver-succeeded.png)
4. All three **Succeeded**. ![](screenshots/29-all-succeeded.png)

| Activity | Duration |
|---|---|
| `run_bronze` | 24s |
| `nb_silver` | 1m 23s |
| `nb_gold` | 51s |

### f. Publish

1. **Publish all** lists `pl_retail_master` as new, then **Publish**. ![](screenshots/30-publish-pending.png)
2. "Deploying changes to the factory". ![](screenshots/31-publishing.png)
3. "Publishing completed, successfully published". ![](screenshots/32-published.png)

### g. Daily trigger `tr_daily_6am`

1. In `pl_retail_master`, **Add trigger > New/Edit**, then open the list and choose **+ New**. ![](screenshots/33-add-triggers.png)
2. The defaults would run the pipeline **every 15 minutes**, so change them before clicking OK. ![](screenshots/34-new-trigger-defaults.png)
3. Set the values below. **Schedule execution times** shows 06:00. ![](screenshots/35-trigger-daily-6am.png)

   | Field | Value |
   |---|---|
   | Name | `tr_daily_6am` |
   | Type | Schedule |
   | Start date | 19 December 2026 |
   | Time zone | Chennai, Kolkata, Mumbai, New Delhi (UTC+5:30) |
   | Recurrence | every 1 day, hour 6, minute 0 |
   | Start trigger on creation | ticked |

4. The pipeline has no parameters. **OK**. ![](screenshots/36-trigger-run-parameters.png)
5. The trigger takes effect only after **Publish all > Publish**. ![](screenshots/37-trigger-publish-pending.png)
6. "Deploying changes to the factory". ![](screenshots/38-trigger-publishing.png)
7. "Successfully published". The toolbar shows **Trigger (1)**. ![](screenshots/39-trigger-published.png)

### h. Stop the trigger

A started daily trigger wakes the SQL database and the cluster every morning, which costs money on the shared subscription, so it was stopped once created. It never fired: the first scheduled run would have been 06:00 on 19 December.

1. **Manage > Author > Triggers**: `tr_daily_6am` is **Started**. ![](screenshots/40-trigger-started.png)
2. Hover over the row and stop it. It shows **Stopped**, with one change waiting to be published. ![](screenshots/41-trigger-stopped-unpublished.png)
3. **Publish all** lists the trigger as edited, then **Publish**. ![](screenshots/42-trigger-stop-publish-pending.png)
4. Published, and the trigger stays **Stopped**. ![](screenshots/43-trigger-stopped-published.png)

To schedule runs again, start it from the same list and publish. The Databricks token expires on 17 January 2027; after that, `ls_databricks` needs a new one.

### i. Check the cluster is terminated

After the run, **Compute** shows `cluster-retail-vinu` terminated, with no active memory or cores. Terminate keeps the cluster's settings for next time; do not delete it, because `ls_databricks` points to it. ![](screenshots/44-cluster-terminated.png)

## ARM template

[`arm_template/`](arm_template/) is the Data Factory export (**Manage → ARM template → Export ARM template**): 4 linked services, 4 datasets, `pl_bronze_ingestion`, `pl_retail_master` and `tr_daily_6am` (stopped). [`ARMTemplateForFactory.json`](arm_template/ARMTemplateForFactory.json) holds them, `factory/` defines the data factory itself, and `linkedTemplates/` is the same content split for linked deployment.

Passwords, keys and tokens are not in the export; supply them as parameters when deploying. The Databricks user in the notebook paths, the workspace URL and the identity IDs are replaced with placeholders, so set those first. The server, storage, user and cluster values also need changing for new resources.

To export it:

1. In ADF Studio open **Manage → ARM template** and choose **Export** on *Export ARM template*. ![](screenshots/45-arm-template-export.png)
2. The notifications panel confirms **ARM template downloaded**. The browser saves `arm_template.zip`. ![](screenshots/46-arm-template-downloaded.png)

## Check

Expected: all activities green. Verified on 18 December 2026: `run_bronze`, `nb_silver` and `nb_gold` all **Succeeded** ([screenshot](screenshots/29-all-succeeded.png)).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
