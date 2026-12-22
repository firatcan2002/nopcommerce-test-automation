# Installation and reconstruction

## Status and scope

This guide reconstructs the working Windows x64 environment using local configuration and prior run evidence. It has not been executed end to end on a second clean computer. The setup procedure below is intended only for a new dedicated instance; it must never be applied to an existing project database or production store.

### Required components

| Component | Verified local version or requirement |
| --- | --- |
| Windows | Windows 11 x64, Windows PowerShell 5.1 |
| nopCommerce | [5.00.2 NoSource Windows x64 package](https://github.com/nopSolutions/nopCommerce/releases/tag/release-5.00.2) |
| PostgreSQL | 18.4, binaries under `%ProgramFiles%\PostgreSQL\18\bin` |
| Python | 3.14.4; dependencies pinned in `requirements.txt` |
| Chrome and ChromeDriver | Compatible local Chrome and ChromeDriver; version 159.0.8154.112 was previously verified on the original machine |
| Reporting | Node.js/npm, Java, Allure CLI from `package-lock.json` |

Download the required installers and store package from their official distribution channels before configuring the store. Keep third-party packages, credentials and all application/database state outside the automation repository.

## 1. Provision an isolated PostgreSQL cluster

Use Windows PowerShell under the account that will later start the store. Verify that the target paths and all three local ports (55432, 8090 and temporary installer port 8091) are unused. If they are occupied, stop and investigate. Do not stop or modify an unrelated process.

```powershell
$state = Join-Path $env:LOCALAPPDATA 'NopSmoke'
$data = Join-Path $state 'data'
$store = Join-Path $state 'store'
$bin = Join-Path $env:ProgramFiles 'PostgreSQL\18\bin'

if (Test-Path $state) { throw 'Existing NopSmoke state found; do not overwrite it.' }
if (Get-NetTCPConnection -State Listen -LocalPort 55432,8090,8091 -ErrorAction SilentlyContinue) {
    throw 'A required port is in use.'
}
New-Item -ItemType Directory -Path $state | Out-Null
& "$bin\initdb.exe" -D $data -U postgres --encoding=UTF8 --auth=scram-sha-256 -W
if ($LASTEXITCODE) { throw 'Cluster initialization failed.' }
```

Choose a new private cluster-admin password at the prompt. The cluster must be owned by the current user. Append the following dedicated settings to the newly generated `postgresql.conf` only:

```powershell
@(
    "listen_addresses = '127.0.0.1'"
    'port = 55432'
) | Add-Content -LiteralPath (Join-Path $data 'postgresql.conf')
& "$bin\pg_ctl.exe" -D $data -l "$state\postgres.log" -w start
if ($LASTEXITCODE) { throw 'Cluster start failed.' }
Get-NetTCPConnection -State Listen -LocalPort 55432 |
    Select-Object LocalAddress,LocalPort,OwningProcess
```

The address must be `127.0.0.1`. Keep the generated SCRAM authentication rules for local connections. Do not enable `trust` or listen on all interfaces.

Create the dedicated login and database, supplying the cluster administrator password interactively when prompted. Set a new strong password for `nop_store` when `createuser` prompts.

```powershell
& "$bin\createuser.exe" -h 127.0.0.1 -p 55432 -U postgres --login --no-superuser --no-createdb --no-createrole --pwprompt nop_store
if ($LASTEXITCODE) { throw 'Store role creation failed.' }
& "$bin\createdb.exe" -h 127.0.0.1 -p 55432 -U postgres -O nop_store nop_qa
if ($LASTEXITCODE) { throw 'Store database creation failed.' }
```

## 2. Prepare PostgreSQL compatibility

The original nopCommerce installation failed at sample import with missing `citext`, a type mapping problem, a missing `DATETIME2FROMPARTS` function and a null-key error. The following function is the exact definition retrieved from the working `nop_qa` database by a read-only query in Stage 8.2.

Connect **only** to the new `nop_qa` database as its owner and enter the SQL below. Verify `current_database()` and `current_user` first.

```powershell
& "$bin\psql.exe" -X -h 127.0.0.1 -p 55432 -U nop_store -d nop_qa -v ON_ERROR_STOP=1
```

```sql
SELECT current_database(), current_user;
CREATE EXTENSION IF NOT EXISTS citext;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE OR REPLACE FUNCTION public.datetime2fromparts(
    integer, integer, integer, integer,
    integer, integer, integer, integer
)
RETURNS timestamp without time zone
LANGUAGE sql
IMMUTABLE STRICT
AS $function$
 SELECT make_timestamp($1,$2,$3,$4,$5,$6+$7 / power(10.0,$8)::double precision);
$function$;

SELECT public.datetime2fromparts(2026, 1, 2, 3, 4, 5, 123, 3);
```

The example should return `2026-01-02 03:04:05.123`. Exit psql with `\q`. The function takes year, month, day, hour, minute, second, fractional units and decimal scale. It uses PostgreSQL timestamp precision and is a scoped workaround for the observed import, with no claim of full SQL Server compatibility or an upstream fix.

If installation fails or creates a partial schema, preserve the failed instance and logs. Do not retry against an already partially imported database without diagnosing it, and do not drop other databases. The original null-key cause was not conclusively isolated.

## 3. Protect the store login with DPAPI

In the same Windows account, enter the password assigned to `nop_store` and write its user-bound DPAPI-encrypted representation to the location expected by the launchers.

```powershell
$secret = Read-Host 'Password for the local nop_store role' -AsSecureString
$secret | ConvertFrom-SecureString |
    Set-Content -LiteralPath (Join-Path $state 'storedb.dpapi')
Remove-Variable secret
```

Use Windows PowerShell with no explicit encryption key. Keep the DPAPI file and the user profile private. It must be recreated on another machine or account; copying it from the original PC will not provision that machine. Never add it to Git.

## 4. Install nopCommerce into the dedicated store directory

Extract `nopCommerce_5.00.2_NoSource_win_x64.zip` into `$store` so that `Nop.Web.exe`, `App_Data`, `Plugins` and the shipped files are immediately inside the store directory.

Run the installer on temporary loopback port 8091 using the local store password via a process environment variable. The following one-time command is for the dedicated installer terminal. Close that terminal after installation to remove its environment variables.

```powershell
$secret = Get-Content (Join-Path $state 'storedb.dpapi') -Raw | ConvertTo-SecureString
$env:PGPASSWORD = [Net.NetworkCredential]::new('', $secret).Password
$env:ASPNETCORE_URLS = 'http://127.0.0.1:8091'
$env:ASPNETCORE_ENVIRONMENT = 'Production'
$env:HTTP_PROXY = 'http://127.0.0.1:1'
$env:HTTPS_PROXY = 'http://127.0.0.1:1'
$env:ALL_PROXY = 'http://127.0.0.1:1'
$env:NO_PROXY = 'localhost,127.0.0.1,::1'
Push-Location $store
try { & .\Nop.Web.exe }
finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
    Pop-Location
}
```

With the installer running, open `http://localhost:8091/`. Use a single browser tab and wait for installation to finish. Avoid refreshes or simultaneous progress requests during sample import; this was associated with failed attempts on the original workstation.

- Use a synthetic administrator email ending in `@example.invalid` and a new private password.
- Select PostgreSQL and the pre-created database `nop_qa`. If using the raw connection string option, enter `Host=127.0.0.1;Port=55432;Database=nop_qa;Username=nop_store;Pooling=true`. The current working instance uses this connection target with its password supplied by `PGPASSWORD`. If the installer requires a password field, enter the same local password privately and ensure the saved connection string is subsequently password-free.
- Enable the English sample data and default theme. Disable newsletter enrollment if presented. Avoid remote integrations and real customer data.
- When installation succeeds, sign in to the administration panel. Set the store URL to `http://localhost:8090/` in **Configuration > Stores** before the final restart.
- Confirm that the local `store\App_Data\appsettings.json` has PostgreSQL as `ConnectionStrings.DataProvider` and a connection string targeting the host, port, database and user above. Do not print or commit the file. If adjusting the generated connection string is necessary, preserve the rest of the local settings and omit the password.

## 5. Configure the sample store and safety settings

Use the administration panel of the isolated store only.

| Area | Required configuration |
| --- | --- |
| Store | English sample catalog and default theme; USD pricing |
| Customer settings | Standard registration; password length 6–64; CAPTCHA off |
| Catalog | Minimum search term 3 |
| Checkout | Anonymous checkout and one-page checkout enabled; cart terms-of-service acceptance required |
| Shipping | `Shipping.FixedByWeightByTotal` enabled. Ground, Next Day Air, and 2nd Day Air all display $0.00 for the tested synthetic addresses. |
| Tax/currency | Tested cart and checkout totals have zero tax; prices exclude tax. Disable automatic exchange-rate updates and keep USD sample prices. |
| Payment methods | `Payments.CheckMoneyOrder` is the sole active payment method; PayPal Commerce and other payment methods disabled |
| External credentials | PayPal client ID and secret, Brevo API/SMTP/marketing automation keys empty. Do not provision real SMTP or external integration credentials. |
| Scheduled tasks | **Send emails** disabled |
| Message templates | Disable `Customer.WelcomeMessage`, `Reminders.RegistrationFollowUp`, every `OrderPlaced.*`, `OrderCancelled.*` and `Reminders.PendingOrderFollowUp*` template across stores/languages |

In typical nopCommerce admin navigation, payment methods, shipping and settings are under **Configuration**, message templates under **Content management**, and scheduled tasks under **System**. Apply the settings to the isolated store and any applicable shared setting scope. Verify that the email queue is empty before testing. The safety script checks the stored values and will reject unsafe settings.

Compare the catalog with the [case catalog](TEST_CASES.md) and [traceability matrix](traceability.md). Local evidence confirms 47 published products and 16 published categories. In particular:

| Product | Expected base price | Quantity/price rule |
| --- | ---: | --- |
| Apple MacBook Pro | $1,800.00 | Purchase quantity 2–10,000 |
| Asus Laptop | $1,500.00 | Default quantity 1 |
| HTC smartphone | $245.00 | Default quantity 1 |
| Beats Pill Wireless Speaker | $79.99 | Unit pricing $19 at 2–4, $17 at 5–9 and $15 at 10+ |

The sample catalog IDs used by the filter selectors must match those in `tests/test_catalog.py`; import the stock English sample data and compare the attributes before executing those cases. The pricing table and expected shipping amounts are local fixture data. They are not universal nopCommerce defaults.

Stop only the temporary Nop.Web process in its dedicated terminal with Ctrl+C. Confirm no listener remains on 8091. Leave the dedicated PostgreSQL cluster running. Start the provisioned store with the repository launcher in the next step so that settings are reloaded and the process listens on 8090.

## 6. Confirm environment and install the automation dependencies

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Store.ps1
```

Keep that terminal open. In another terminal load `http://localhost:8090/` and check:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 8090,55432 |
    Select-Object LocalAddress,LocalPort,OwningProcess
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Assert-CheckoutSafety.ps1
```

Expected listeners are both IPv4 loopback; the safety check must emit `Local checkout safety verified.` It matches store-owned database sockets to live `nop_qa` sessions and checks the payment and email configuration. If the store has no live database session, load its local storefront and retry the check. If the safety check fails, do not run data-creating tests.

ChromeDriver must be available locally before execution because Selenium Manager runs offline. Use a locally installed driver compatible with the installed Chrome; the original machine resolved the driver from its local Selenium cache. Confirm Chrome and driver versions match. For a smoke run that keeps reports separate, follow [PRESENTATION.md](PRESENTATION.md). After smoke validation, run the full suite with the normal runner.

If launching Windows PowerShell from PowerShell 7 fails to load security modules, use a fresh Windows PowerShell 5.1 terminal. The test's safety helper removes the inherited `PSMODULEPATH` in the child process to avoid the observed incompatibility.

## 7. Reproduction evidence and limits

On the original workstation, the loopback listeners and database compatibility function were verified; the independent setup was restarted successfully, the Stage 8.1 full Headless run passed 108/108, and its representative Slow test passed. The raw reports and source manifests are local; aggregate screenshots are in [README](../README.md).

The second-computer setup, reboot rehearsal and physical internet-disconnection rehearsal remain unverified. The browser proxy and store process HTTP(S) proxy protect clients that respect those configurations. Full server-level network isolation has not been established or tested. In Stage 8.1 an unexpected established HTTPS connection triggered fail-closed order safety checks, and the store was restarted with process-local proxy settings before successful reruns.

Keep the store, database, DPAPI file, package files, raw reports and any failure evidence private. Preserve all failed installation results and avoid disabling the test safety checks to make an environment appear functional.
