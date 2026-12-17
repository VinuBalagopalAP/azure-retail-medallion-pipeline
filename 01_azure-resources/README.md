# Azure resources

Create everything inside one resource group and one region. The subscription is shared, so every name carries a `-vinu` suffix to avoid clashing with other people's resources.

**Status:** in progress (resource group created, 17 December 2026)

## Steps

- [x] Resource group `rg-retail-vinu`, region India South Central
- [ ] Azure SQL Database (turn on *Allow Azure services* in the server firewall, add your client IP)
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

## Check

Resource names and regions go in the resource table in the [main README](../README.md).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
