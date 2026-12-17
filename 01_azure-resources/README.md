# Azure resources

Create everything inside one resource group and deploy resources to one region, **Central India**. The subscription is shared, so every name carries a `-vinu` suffix to avoid clashing with other people's resources.

**Status:** in progress (resource group and Azure SQL Database created, 17 December 2026)

## Steps

- [x] Resource group `rg-retail-vinu` (group metadata region India South Central)
- [x] Azure SQL logical server `sql-retail-vinu`, Central India (created in the same wizard as the database)
- [x] Azure SQL Database `retaildb-vinu` on that server
- [x] SQL server network access: public access on for selected networks, *Allow Azure services* on, client IP allowed (done in [Step 2](../02_sql-source/README.md#connecting-to-the-database))
- [ ] ADLS Gen2 storage account (hierarchical namespace on), container `retail` with `bronze/`, `silver/`, `gold/`
- [ ] Azure Data Factory instance
- [ ] Azure Databricks workspace and a small single-node cluster
- [ ] Power BI Desktop (Windows only)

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

Open items:
- Network access is a **server** setting, not a database one. The server was created with public access off and *Allow Azure services* set to No, so the Query editor could not connect. This was fixed on 17 December 2026 and is documented with screenshots in [Step 2](../02_sql-source/README.md#connecting-to-the-database).
- Cost: the 247 USD estimate already includes the 37% Azure Hybrid Benefit discount. If you don't hold a SQL Server licence with Software Assurance, set it to No (the price goes up). For 45 rows the free serverless offer, or Serverless with auto-pause, is a better fit than provisioned compute.


## Check

Resource names and regions go in the resource table in the [main README](../README.md).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
