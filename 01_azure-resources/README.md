# Azure resources

Create everything inside one resource group and deploy resources to one region, **Central India**. The subscription is shared, so every name carries a `-vinu` suffix to avoid clashing with other people's resources.

**Status:** done. All five resources were created on 18 December 2026; the cluster followed in Step 4 and Power BI was set up in Step 8.

## Steps

- [x] Resource group `rg-retail-vinu` (group metadata region India South Central)
- [x] Azure SQL logical server `sql-retail-vinu`, Central India (created in the same wizard as the database)
- [x] Azure SQL Database `retaildb-vinu` on that server
- [x] SQL server network access: public access on for selected networks, *Allow Azure services* on, client IP allowed (done in [Step 2](../02_sql-source/README.md#connecting-to-the-database))
- [x] ADLS Gen2 storage account `storageretailvinu` (hierarchical namespace on), container `retail` with `bronze/`, `silver/`, `gold/`
- [x] Azure Data Factory `adf-retail-vinu`, Central India (first created in East US by mistake, deleted and recreated)
- [x] Azure Databricks workspace `dbw-retail-vinu` (Hybrid, Premium, Central India)
- [x] A small single-node cluster (created in [Step 4](../04_databricks-connection/README.md))
- [x] Power BI in the browser, opened from the Fabric portal (https://app.fabric.microsoft.com/home?experience=power-bi) and signed in with a workspace to use. No Power BI Desktop is needed. (Done in [Step 8](../08_power-bi/README.md).)

## 1. Resource group

Subscription `Azure subscription 1`, name `rg-retail-vinu`, region India South Central, no tags.

| Basics | Review + create | Created |
|---|---|---|
| ![Create a resource group](screenshots/01-create-resource-group.png) | ![Review and create](screenshots/02-review-and-create.png) | ![Resource group overview](screenshots/03-resource-group-created.png) |

The overview shows no resources yet and no deployments, as expected for a new group.

Account details and the subscription ID are covered in the screenshots.

## 2. Azure SQL server and database

The server and the database are created from one wizard, in one deployment (`newDatabaseNewServer`), so the resource group ends up with two resources: the SQL server and the SQL database. The inner steps, in the order they were done:

**a. Start from the resource group.** In `rg-retail-vinu` choose Create, search the Marketplace for "sql database", open the Microsoft *SQL Database* tile, keep the plan *SQL Database* and press Create.

| Marketplace search | SQL Database listing |
|---|---|
| ![Marketplace search](screenshots/04-sql-marketplace-search.png) | ![SQL Database listing](screenshots/05-sql-database-listing.png) |

**b. Create the server** (*Create new* next to the Server field). Name `sql-retail-vinu`, which gives the endpoint `sql-retail-vinu.database.windows.net`. Location Central India, SQL authentication only (not Entra), admin login `vinuadmin`. The password is not stored in this repo. Press OK to return to the database form.

![Create SQL Database Server](screenshots/06-sql-server-creation.png)

**c. Fill in the database basics.** Database name `retaildb-vinu`, server `sql-retail-vinu`, no elastic pool, workload environment *Production*. The default compute is **Hyperscale, about 587 USD a month**, which is far more than this project needs, so it is changed in the next step. The page also offers a free serverless database (the *Apply offer* button), which was not used.

![Basics with Hyperscale default](screenshots/07-sql-basics-hyperscale-default.png)

**d. Configure compute.** *Configure database* opens a panel: service tier General Purpose, compute tier Provisioned, Standard-series (Gen5), 2 vCores, 16 GB max size, zone redundancy No, then Apply. *Azure Hybrid Benefit* was left on **Yes** with the licence confirmation box ticked, which is what takes 37% off the estimate.

![Configure compute and storage](screenshots/08-sql-configure-compute.png)

**e. Back on Basics.** The summary now reads General Purpose, 2 vCores, 16 GB, estimate 247.19 USD a month. Backup storage redundancy is set to *Locally-redundant*, the cheapest option.

| Basics after configuring | Backup redundancy |
|---|---|
| ![Basics, General Purpose](screenshots/09-sql-basics-general-purpose-free-offer.png) | ![Backup redundancy](screenshots/10-sql-basics-backup-redundancy.png) |

**f. Review + create.** The Networking, Security, Additional settings and Tags tabs were left on their defaults. Create stays greyed out while validation runs, then turns active. The review shows Allow Azure services **No**, TLS 1.2, no private endpoint, service-managed encryption key, a blank database and collation `SQL_Latin1_General_CP1_CI_AS`.

| Review, top (Create still greyed out) | Review, bottom (Create now active) |
|---|---|
| ![Review, top](screenshots/11-sql-review-and-create.png) | ![Review, bottom](screenshots/12-sql-review-security-additional.png) |

**g. Deploy.** Create starts the deployment, which finishes within a few minutes with "Your deployment is complete". *Go to resource* opens the database, status **Online**, location Central India, pricing tier General Purpose Gen5 2 vCores, server `sql-retail-vinu.database.windows.net`. "No restore point available" is normal for a database this new.

| Deploying | Deployed | Database overview |
|---|---|---|
| ![Deployment in progress](screenshots/13-sql-deployment-in-progress.png) | ![Deployment complete](screenshots/14-sql-deployment-complete.png) | ![Database overview](screenshots/15-sql-database-overview.png) |

## 3. ADLS Gen2 storage account

A storage account with the hierarchical namespace turned on is what makes it Data Lake Storage Gen2. Steps in order:

**a. Start from the Marketplace.** Search "storage account", open the Microsoft *Storage account* tile and press Create.

| Marketplace search | Storage account listing |
|---|---|
| ![Marketplace search](screenshots/16-storage-marketplace-search.png) | ![Storage account listing](screenshots/17-storage-listing.png) |

**b. Basics.** Resource group `rg-retail-vinu`, name `storageretailvinu`, region **India South Central**, primary service *Azure Blob Storage or Azure Data Lake Storage*, performance *Standard*, redundancy *Locally redundant storage (LRS)*, the cheapest option.

![Storage basics](screenshots/18-storage-basics.png)

**c. Advanced: enable the hierarchical namespace.** This checkbox is the important one, and it can only be set at creation. NFS v3 and SFTP stay off and the access tier stays Hot.

![Advanced, hierarchical namespace](screenshots/19-storage-advanced-hierarchical-namespace.png)

**d. Review + create.** Networking, Data protection, Security, Encryption and Tags were left on defaults. The review shows hierarchical namespace Enabled, public network access enabled from all networks, and blob and container soft delete on for 7 days.

![Storage review](screenshots/20-storage-review-and-create.png)

**e. Deploy.** The deployment started at 11:02 PM and finished in under a minute.

| Deploying | Deployed |
|---|---|
| ![Storage deploying](screenshots/21-storage-deployment-in-progress.png) | ![Storage deployed](screenshots/22-storage-deployment-complete.png) |

**f. Check the account.** On the overview, *Hierarchical namespace* reads **Enabled** under Data Lake Storage, the account kind is StorageV2, replication LRS and the provisioning state Succeeded.

![Storage overview](screenshots/23-storage-overview.png)

**g. Create the container and the layer folders.** Under Data storage → Containers (only the system `$logs` container exists at first), *Add container* named `retail` with access level Private. Inside `retail`, *Add Directory* three times: `bronze`, `silver` and `gold`.

| New container | Bronze, silver and gold |
|---|---|
| ![New container retail](screenshots/24-storage-new-container-retail.png) | ![Layer folders](screenshots/25-storage-bronze-silver-gold-folders.png) |

## 4. Azure Data Factory

**a. Start from the resource group.** In `rg-retail-vinu` choose Create, search the Marketplace for "Azure Data Factory", open the Microsoft *Data Factory* tile and press Create.

| Marketplace search | Data Factory listing |
|---|---|
| ![ADF marketplace search](screenshots/26-adf-marketplace-search.png) | ![ADF listing](screenshots/27-adf-listing.png) |

**b. Basics.** Resource group `rg-retail-vinu`, name `adf-retail-vinu`, version V2, region **Central India**. The region field defaults to East US, so it has to be changed by hand. The page also recommends Fabric Data Factory instead, which is not used here.

The first attempt was left on East US. That put the data factory in a different region from the SQL server and the lake, so it was deleted (the resource group briefly showed only three resources) and created again with the same name in Central India. The screenshots below are from the second, correct attempt.

![ADF basics, Central India](screenshots/28-adf-basics.png)

**c. Review + create.** Git configuration, Networking, Advanced and Tags were left on defaults, so ADF connects over a public endpoint and has no Git repository linked. The review shows Region **Central India**.

![ADF review](screenshots/29-adf-review-and-create.png)

**d. Deploy.** The deployment started at 12:01 AM on 18 December and finished within about a minute ("Your deployment is complete").

![ADF deployment complete](screenshots/30-adf-deployment.png)

## 5. Azure Databricks workspace

**a. Marketplace search.** From the resource group choose Create, search "azure databricks" and open the Microsoft "Azure Databricks" tile (the other results are third-party add-ons).

![Marketplace search](screenshots/32-databricks-marketplace-search.png)

**b. Listing.** Subscription `Azure subscription 1`, plan "Azure Databricks", then Create.

![Listing](screenshots/33-databricks-listing.png)

**c. Basics.** Resource group `rg-retail-vinu`, workspace name `dbw-retail-vinu`, region Central India, pricing tier **Premium** (the form's recommended default, so it was left alone). Two things differ from the defaults:
- **Workspace type: Hybrid.** The form defaults to Serverless, which uses Databricks-managed storage and serverless compute and has no classic cluster in your own subscription. This project reads the lake with a small cluster, so Hybrid ("compute and storage in your Azure account, supports custom compute") is the right choice.
- **Managed Resource Group name:** `databricks-rg-dbw-retail-vinu`. The field appears after choosing Hybrid and is optional; naming it keeps the `-vinu` convention instead of a random suffix. Databricks keeps its own network, storage account and VMs there, so nothing in it should be edited by hand.

![Basics with Hybrid](screenshots/34-databricks-basics-hybrid.png)

**d. Review + create.** Networking, Encryption, Security & compliance and Tags were left on defaults. Validation succeeded. Secure Cluster Connectivity (No Public IP) is Yes by default, so cluster nodes get no public IPs, and Databricks adds a NAT gateway in the managed group (a small hourly cost). No custom VNet, no customer-managed keys, no compliance profile.

![Review + create](screenshots/35-databricks-review-and-create.png)

**e. Deploy.** The deployment started at 12:11 AM on 18 December and was complete by 12:18 AM at the latest.

![Deployment in progress](screenshots/36-databricks-deployment-in-progress.png)
![Deployment complete](screenshots/37-databricks-deployment-complete.png)

**f. Workspace overview.** Status Active, workspace type Hybrid, Premium, Central India, Enable No Public IP Yes, managed group `databricks-rg-dbw-retail-vinu`. The workspace URL and the subscription ID are redacted in the screenshot. *Launch Workspace* opens the Databricks UI, where the cluster is created in Step 4.

![Workspace overview](screenshots/38-databricks-overview.png)

**g. Launch the workspace.** *Launch Workspace* signs in with the same Azure account and opens the Databricks home page for `dbw-retail-vinu`. The left menu has Workspace (notebooks), Compute (clusters) and Jobs & Pipelines, which Steps 4 to 7 use. The "Set up your workspace" and Genie banners can be ignored.

![Databricks home](screenshots/39-databricks-workspace-home.png)

## 6. Resource group check

The resource group now holds five resources: the data factory, the SQL database, the SQL server, the storage account and the Databricks workspace. The Databricks managed resource group (`databricks-rg-dbw-retail-vinu`) is separate and appears in the subscription's resource group list. The screenshot below was taken before Databricks existed, so it shows the first four.

![All resources](screenshots/31-resource-group-all-resources.png)

Regions:

| Resource | Region |
|---|---|
| SQL server and database | Central India |
| Data factory | Central India |
| Databricks workspace | Central India |
| Storage account | India South Central |

The storage account is the one remaining difference. India South Central is also the resource group's own location (metadata only), so it is fine to leave: ADF in Central India reaches the lake over the public endpoint either way. If everything must be in Central India, the storage account would also have to be recreated, because a hierarchical namespace cannot be changed after creation and an account cannot be moved between regions.

Network access is a **server** setting, not a database one. The server was created with public access off and *Allow Azure services* set to No, so the Query editor could not connect. This was fixed on 17 December 2026 and is documented with screenshots in [Step 2](../02_sql-source/README.md#connecting-to-the-database).

Open items:

- Cost: the 247 USD estimate already includes the 37% Azure Hybrid Benefit discount. If you don't hold a SQL Server licence with Software Assurance, set it to No (the price goes up). For 45 rows the free serverless offer, or Serverless with auto-pause, is a better fit than provisioned compute.


## Check

Resource names and regions go in the resource table in the [main README](../README.md).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
