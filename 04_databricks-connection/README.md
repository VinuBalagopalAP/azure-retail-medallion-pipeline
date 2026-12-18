# Databricks to ADLS connection

Let Databricks read and write the lake without pasting keys into notebooks.

**Status:** complete. `00_config` ran on `cluster-retail-vinu` and listed the four Bronze folders.

## Steps

- [x] Create Key Vault `kv-retail-vinu` and add the storage key as secret `adls-key`
- [x] Create the Key Vault-backed secret scope `retail-scope`
- [x] Notebook [`00_config`](00_config.py): set the Spark config and the `bronze_path`, `silver_path`, `gold_path` variables
- [x] Check: `dbutils.fs.ls(bronze_path)` lists customer, product, store, transaction

## a. Create the Key Vault

1. **Basics:** resource group `rg-retail-vinu`, name `kv-retail-vinu`, Central India, Standard. ![](screenshots/01-key-vault-basics.png)
2. Recovery options left at the defaults: soft delete 90 days, purge protection off. ![](screenshots/02-key-vault-recovery-options.png)
3. **Access configuration** defaults to Azure role-based access control. ![](screenshots/03-access-config-rbac-default.png)
4. **Networking:** public access from all networks. ![](screenshots/04-key-vault-networking.png)
5. The first review still showed RBAC, so it was changed before creating. ![](screenshots/05-review-rbac-before-change.png)
6. Switch to **Vault access policy**. The creator gets an access policy with Get, List and Set on secrets. ![](screenshots/06-access-config-vault-policy.png)
7. Review shows "Vault access policy", then **Create**. ![](screenshots/07-review-vault-policy.png)
8. Deployment in progress. ![](screenshots/08-deployment-in-progress.png)
9. Deployment complete. ![](screenshots/09-deployment-complete.png)
10. Vault overview. ![](screenshots/10-key-vault-overview.png)

Why access policy: with RBAC, roles must be assigned before anyone can add or read a secret, and that needs role-assignment rights on the shared subscription.

## b. Add the storage key as a secret

1. `storageretailvinu`, **Security + networking**, **Access keys**: copy key1 while it stays masked. ![](screenshots/11-storage-access-keys.png)
2. A secret is not a key. **Objects, Keys** creates encryption keys and has no field for a value. ![](screenshots/12-keys-page-not-secrets.png)
3. Open **Objects, Secrets**, then **+ Generate/Import**. ![](screenshots/13-secrets-empty.png)
4. Upload options **Manual**, name `adls-key`, paste key1 as the value, **Create**. ![](screenshots/14-create-secret-adls-key.png)
5. `adls-key` is listed as Enabled. ![](screenshots/15-secret-created.png)

## c. Secret scope values

**Settings, Properties** gives the two values the scope form needs: **Vault URI** (DNS Name) and **Resource ID**. ![](screenshots/16-key-vault-properties.png)

## d. Create the secret scope

1. Get the workspace URL from the `dbw-retail-vinu` overview. ![](screenshots/17-databricks-workspace-overview.png)
2. Copy the vault's **Resource ID** from **Properties**. ![](screenshots/18-key-vault-resource-id-copied.png)
3. Copy the **Vault URI** from the vault overview. ![](screenshots/19-key-vault-uri-copied.png)
4. Open `<workspace URL>#secrets/createScope`. Scope name `retail-scope`, manage principal **Creator**, DNS Name = Vault URI, Resource ID = the vault's Resource ID. ![](screenshots/20-create-secret-scope-form.png)
5. **Create** confirms that `retail-scope` was added. Its secrets are managed in Key Vault. ![](screenshots/21-secret-scope-created.png)

## e. Create the cluster

1. **Compute, All-purpose compute** has no compute yet. ![](screenshots/22-compute-page-empty.png)
2. The default form: single node `Standard_D4ds_v5`, 20 minute auto-terminate, Photon on. The banner says the size was reduced to fit the quota and that Central India has limited VM capacity. ![](screenshots/23-create-compute-defaults.png)
3. Changed before creating: name `cluster-retail-vinu`, Photon off (2 to 1 DBU/h), access mode **Dedicated**. ![](screenshots/24-create-compute-dedicated.png)

## f. Import and run `00_config`

1. In the home folder, **Create, Folder**: `retail-pipeline`. ![](screenshots/25-new-workspace-folder.png)
2. **Import** `00_config.py` into the folder. It arrives as a notebook. ![](screenshots/26-notebook-imported.png)
3. After **Run all**, the cells wait while the cluster starts. ![](screenshots/27-cluster-starting.png)
4. The cells ran once the cluster started. `display(dbutils.fs.ls(bronze_path))` lists `customer/`, `product/`, `store/` and `transaction/`. ![](screenshots/28-config-run-bronze-listing.png)
5. The cluster is running with 16 GB, 4 cores and one notebook attached. ![](screenshots/29-cluster-running.png)

## Check

Production alternative: a service principal or a Unity Catalog external location.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
