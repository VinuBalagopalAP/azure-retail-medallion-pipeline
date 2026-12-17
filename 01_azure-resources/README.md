# Azure resources

Create everything inside one resource group and one region.

**Status:** not started

## Steps

- [ ] Azure SQL Database `retaildb` (turn on *Allow Azure services* in the server firewall, add your client IP)
- [ ] ADLS Gen2 storage account (hierarchical namespace on), container `retail` with `bronze/`, `silver/`, `gold/`
- [ ] Azure Data Factory instance
- [ ] Azure Databricks workspace and a small single-node cluster
- [ ] Power BI Desktop (Windows only)

## Check

Resource names and regions go in the resource table in the [main README](../README.md).

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
