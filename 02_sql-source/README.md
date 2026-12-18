# SQL source tables

Load the three source tables into Azure SQL DB. Order matters: `products`, `stores`, then `transactions` (it has foreign keys to both).

**Status:** done (tables loaded and counts verified, 17 December 2026)

## Steps

- [x] Save the DDL and inserts from [the brief](../docs/project-3-brief.docx) as `.sql` files: [`01_products.sql`](01_products.sql), [`02_stores.sql`](02_stores.sql), [`03_transactions.sql`](03_transactions.sql)
- [x] Server network access: public access on for selected networks, *Allow Azure services* on, client IP allowed ([details below](#connecting-to-the-database))
- [x] Sign in to the Query editor as `vinuadmin` and see `retaildb-vinu` with its `dbo` schema
- [x] Run the three scripts in that order in the Query editor (`products`, `stores`, then `transactions`)
- [x] Run [`04_verify_counts.sql`](04_verify_counts.sql) and confirm products 10, stores 5, transactions 30

## Connecting to the database

The Query editor could not connect straight away. Three things had to be fixed on the **server** `sql-retail-vinu`, not the database, in this order:

**1. Sign in.** Open `retaildb-vinu` → Query editor, choose *SQL authentication* and sign in as `vinuadmin`.

![Query editor sign-in](screenshots/01-query-editor-sign-in.png)

**2. Error: public access is off.** The server was created with public network access disabled, so the first attempt failed with "Public access is turned off for this server". The *Go to Networking settings* link opens the server's Networking page.

![Public access off](screenshots/02-error-public-access-off.png)

**3. Turn public access on for selected networks.** On Networking → Public access, set *Public network access* to **Selected networks** (the page warns that the value must be saved). The firewall rules list starts empty, and the page offers *Add your client IPv4 address*.

![Networking, public access](screenshots/03-networking-public-access.png)

**4. Allow Azure services.** Further down, under Exceptions, tick **Allow Azure services and resources to access this server** (this is what lets Azure Data Factory and Databricks reach the database later), then Save.

![Allow Azure services](screenshots/04-networking-allow-azure-services.png)

**5. Error: your IP is not allowed.** Back in the Query editor the next attempt failed with "Your IP address isn't allowed to access this server". The error offers an *Allowlist IP … on server sql-retail-vinu* link.

![IP not allowed](screenshots/05-error-ip-not-allowed.png)

**6. Allowlist the client IP.** Clicking the link adds a firewall rule for your current public IP and shows "Successfully updated server firewall rules". The rule can take up to about 5 minutes to take effect, so Connect is pressed again. (The IP address is blacked out in these screenshots. It is a home or office address that changes, so the rule will need to be refreshed if your IP changes.)

![Firewall rule updated](screenshots/06-firewall-rule-updated.png)

**7. Connected.** The Query editor opens with the Explorer showing `retaildb-vinu` → `dbo` and a Queries folder, and a *New query* button. No tables exist yet.

![Query editor connected](screenshots/07-query-editor-connected.png)

## Loading and verifying the tables

Each script was opened in the Query editor (*New query*, paste, *Run*) and saved under its own name, in the order `01_products.sql`, `02_stores.sql`, `03_transactions.sql`, then `04_verify_counts.sql`. Order matters because `transactions` has foreign keys to `products` and `stores`.

The final screen shows the result:
- The Explorer lists `retaildb-vinu` → `dbo` → Tables: **products**, **stores**, **transactions**.
- The four saved queries appear under Queries and as tabs above the editor.
- Running `04_verify_counts.sql` returns **products 10, stores 5, transactions 30** ("Succeeded", 3 rows), which matches the brief.

![Tables created and counts verified](screenshots/08-tables-created-and-counts-verified.png)

Only this final screen was captured. There are no separate screenshots of scripts 01 to 03 running, but the three tables and the correct row counts show they all ran.

## Recreating the database (18 December 2026)

`retaildb-vinu` was deleted to stop the provisioned compute charges (the server `sql-retail-vinu` was kept), then created again under the same name, so `ls_azuresql` needs no change. The three scripts were run again in the same order.

1. `01_products.sql`: 10 rows inserted. ![](screenshots/09-recreated-products-loaded.png)
2. `02_stores.sql`: 5 rows inserted. ![](screenshots/10-recreated-stores-loaded.png)
3. `03_transactions.sql`: 30 rows inserted. ![](screenshots/11-recreated-transactions-loaded.png)
4. `04_verify_counts.sql`: products 10, stores 5, transactions 30. ![](screenshots/12-recreated-counts-verified.png)

## Check

Expected: `SELECT COUNT(*)` returns 10, 5 and 30.

See the [build guide](../docs/build-guide.pdf) for the full walkthrough.
