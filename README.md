# E-Commerce Test Automation

Forty-five independent Selenium tests exercise a local nopCommerce 5.00.2 sample store. The suite includes five smoke cases, twenty search and catalog cases, and twenty registration, login and session cases. Each test opens a fresh Chrome session and closes it even after a failure. Authentication tests use synthetic credentials generated at runtime.

## Page Object Model (POM)

The tests use Page Objects to keep Selenium selectors and page interactions in one place. Assertions stay in the test modules.

| File | Responsibility |
| --- | --- |
| `pages/base_page.py` | Shared visibility wait, highlighting, clicks, input and text reads |
| `pages/home_page.py` | Storefront, featured products and navigation |
| `pages/product_page.py` | Product details |
| `pages/login_page.py` | Login form and validation |
| `pages/registration_page.py` | Registration form, validation and completion |
| `pages/account_page.py` | Protected customer information page |
| `pages/cart_page.py` | Shopping cart |
| `pages/catalog_page.py` | Shared catalog products and empty results |
| `pages/search_page.py` | Search validation |
| `pages/category_page.py` | Category navigation, filters and sorting |
| `tests/conftest.py` | Browser lifecycle, home fixture, run options and failure reports |
| `tests/test_smoke.py` | TC001–TC005 smoke scenarios |
| `tests/test_search.py` | TC006–TC013 search scenarios |
| `tests/test_catalog.py` | TC014–TC025 category, filter and sorting scenarios |
| `tests/test_auth.py` | TC026–TC045 registration, login and session scenarios |

The `home` fixture opens the storefront and returns a `HomePage`. Navigation methods create the destination Page Object with the same Chrome session and optional Highlighter.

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

For authentication testing, use standard registration and disable the `Customer.WelcomeMessage` and `Reminders.RegistrationFollowUp` message templates in the isolated local store. The browser sessions block non-loopback web traffic, and Selenium Manager runs offline. Each registration deselects the newsletter option. Test accounts use unique `qa-stage4-...@example.invalid` addresses and randomly generated passwords. These synthetic customer records remain in the local database.

To recreate the test dependencies, use Python 3.14, Chrome, Node.js, npm and Java.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
```

On another workstation, provision a separate [nopCommerce installation](https://github.com/nopSolutions/nopCommerce/releases/tag/release-5.00.2) with English sample data and the default theme on the same loopback URL. Start it independently before using the test runner. ChromeDriver needs to be available locally before starting the tests.

See the [45 test cases](docs/TEST_CASES.md), [requirements matrix](docs/traceability.md), [installation findings](docs/installation.md) and [project progress](docs/PROGRESS.md).
