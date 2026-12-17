# Azure resources

Create everything inside one resource group and deploy resources to one region, **Central India**. The subscription is shared, so every name carries a `-vinu` suffix to avoid clashing with other people's resources.

**Status:** in progress (resource group and Azure SQL Database created, 17 December 2026)

## Steps

- [x] Resource group `rg-retail-vinu` (group metadata region India South Central)
- [x] Azure SQL Database `retaildb-vinu` on server `sql-retail-vinu`, Central India
- [ ] SQL server firewall: turn on *Allow Azure services* and add your client IP (it was set to No at creation)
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

## 2. Azure SQL Database

Server `sql-retail-vinu` (new), database `retaildb-vinu`, region Central India, SQL authentication with admin login `vinuadmin`. Compute is General Purpose, Gen5, 2 vCores, 16 GB, no zone redundancy. The database came up Online.

| Review + create | Deploying | Deployed | Database overview |
|---|---|---|---|
| ![SQL review and create](screenshots/04-sql-review-and-create.png) | ![Deployment in progress](screenshots/05-sql-deployment-in-progress.png) | ![Deployment complete](screenshots/06-sql-deployment-complete.png) | ![Database overview](screenshots/07-sql-database-overview.png) |

Open items:
- *Allow Azure services and resources to access this server* was **No** on the review page. ADF cannot connect until it is Yes. Set it in the server's Networking page and add your client IP.
- The review page estimated about 247 USD a month for provisioned 2 vCore compute. For 45 rows, consider the Serverless tier with auto-pause or a small DTU tier before leaving it running.
- Collation `SQL_Latin1_General_CP1_CI_AS`, minimum TLS 1.2, no private endpoint.

## Check

Resource names and regions go in the resource table in the [main README](../README.md).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
