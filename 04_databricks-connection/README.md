# Databricks to ADLS connection

Let Databricks read and write the lake without pasting keys into notebooks.

**Status:** not started

## Steps

- [ ] Store the storage key in a Key Vault-backed secret scope (`retail-scope`)
- [ ] Notebook `00_config`: set the Spark config and the `bronze_path`, `silver_path`, `gold_path` variables
- [ ] Check: `dbutils.fs.ls(bronze_path)` lists customer, product, store, transaction

## Check

Production alternative: a service principal or a Unity Catalog external location.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
