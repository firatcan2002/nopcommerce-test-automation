# E-Commerce Test Automation

Five independent Selenium smoke tests exercise a local nopCommerce 5.00.2 sample store as a guest. Each test opens a fresh Chrome session and closes it even after a failure. No test submits credentials or places an order.

## Run on the configured Windows workstation

Open PowerShell in the repository. Start the store and leave that terminal open.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Store.ps1
```

The launcher starts PostgreSQL 18 if needed and checks a SQL query before launching the store. Wait for the [storefront](http://localhost:8090/) to load. Use a second terminal for one of the following commands.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Headless
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Slow
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Test test_product_details
```

Slow mode outlines each explicitly inspected element in red for 0.7 seconds. WebDriverWait handles readiness in both modes. The runner preserves pytest failures and generates local reports in `allure-report/index.html` and `test-results/report.html`. Each run replaces the current reports. PNG and text evidence for failures remains under `test-results/failures` when Chrome is available.

## Environment

The application and its database are separate from this repository. The launchers assume an existing, user-owned installation under `%LOCALAPPDATA%\NopSmoke` with a PostgreSQL data directory, a Windows x64 store package and a Windows DPAPI-protected database secret. Run them under the account that provisioned the environment. A clone alone does not provision the store.

To recreate the test dependencies, use Python 3.14, Chrome, Node.js, npm and Java.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
```

On another workstation, provision a separate [nopCommerce installation](https://github.com/nopSolutions/nopCommerce/releases/tag/release-5.00.2) with English sample data and the default theme on the same loopback URL. Start it independently before using the test runner. ChromeDriver needs to be available locally for offline runs.

See the [requirements matrix](docs/traceability.md), [installation findings](docs/installation.md) and [project progress](docs/PROGRESS.md).
