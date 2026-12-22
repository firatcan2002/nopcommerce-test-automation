# E-Commerce Test Automation

One hundred and eight independent Selenium tests exercise a local nopCommerce 5.00.2 sample store. The suite includes five smoke cases, twenty search and catalog cases, twenty registration, login and session cases, twenty-five shopping cart and wishlist cases, twenty checkout and local order cases, and eighteen additional validation, access control, business rule and state transition cases. Each test opens a fresh Chrome session and closes it even after a failure. Authentication and checkout tests use synthetic credentials and addresses generated at runtime.

## Page Object Model (POM)

The tests use Page Objects to keep Selenium selectors and page interactions in one place. Assertions stay in the test modules.

| File | Responsibility |
| --- | --- |
| `pages/base_page.py` | Shared visibility wait, highlighting, clicks, input, notifications and monetary parsing |
| `pages/home_page.py` | Storefront, featured products and navigation |
| `pages/product_page.py` | Product details, cart and wishlist actions |
| `pages/login_page.py` | Login form and validation |
| `pages/registration_page.py` | Registration form, validation and completion |
| `pages/account_page.py` | Protected customer information, password change and order history navigation |
| `pages/change_password_page.py` | Password change form and validation |
| `pages/shopping_list_page.py` | Shared product rows, quantity handling and removal |
| `pages/cart_page.py` | Cart updates, totals and checkout entry |
| `pages/wishlist_page.py` | Wishlist updates and selected-item transfer to cart |
| `pages/checkout_page.py` | Checkout prerequisites, address steps, shipping, local payment and summary |
| `pages/order_page.py` | Completion, customer order history, authorization checks, order details and cancellation |
| `pages/catalog_page.py` | Shared catalog products and empty results |
| `pages/search_page.py` | Search validation |
| `pages/category_page.py` | Category navigation, filters and sorting |
| `tests/conftest.py` | Browser lifecycle, home fixture, run options and failure reports |
| `tests/test_smoke.py` | TC001–TC005 smoke scenarios |
| `tests/test_search.py` | TC006–TC013 search scenarios |
| `tests/test_catalog.py` | TC014–TC025 category, filter and sorting scenarios |
| `tests/test_auth.py` | TC026–TC045 registration, login and session scenarios |
| `tests/test_shopping.py` | TC046–TC070 cart addition, quantity, removal, pricing and wishlist scenarios |
| `tests/test_checkout.py` | TC071–TC090 checkout, addresses, shipping, offline payment and order verification |
| `tests/test_extended.py` | TC091–TC108 additional validation, access controls, tier pricing and state transitions |
| `scripts/Assert-CheckoutSafety.ps1` | Read-only verification of the isolated checkout payment and email configuration |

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

For a five-case smoke demonstration that preserves the full-suite reports, use the separate commands in the [presentation guide](docs/PRESENTATION.md).

## Environment

The application and its database are separate from this repository. The launchers assume an existing, user-owned installation under `%LOCALAPPDATA%\NopSmoke` with a PostgreSQL data directory, a Windows x64 store package and a Windows DPAPI-protected database secret. Run them under the account that provisioned the environment. A clone alone does not provision the store.

For authentication testing, use standard registration and disable the `Customer.WelcomeMessage` and `Reminders.RegistrationFollowUp` message templates in the isolated local store. The browser sessions block non-loopback web traffic, and Selenium Manager runs offline. Each registration deselects the newsletter option. Test accounts use unique `qa-stage4-...@example.invalid` addresses and randomly generated passwords. These synthetic customer records remain in the local database.

The cart and wishlist scenarios use independent guest sessions and the local sample catalog. The Apple MacBook Pro accepts quantities from 2 to 10,000. The Beats Pill Wireless Speaker is priced at $79.99 for one unit and $19.00 per unit at the two-unit tier. All monetary assertions use `Decimal`.

Checkout testing requires the isolated `nop_qa` store and `Payments.CheckMoneyOrder` as its sole active payment method. The local configuration has PayPal Commerce deactivated, the Send emails scheduled task disabled, and the order-placed, order-cancelled and pending-order reminder templates disabled. The safety script checks these prerequisites before checkout tests and again before order confirmation. The payment method is automatically selected, as the store bypasses selection when only one method is active. Orders use unique `qa-stage6-order-...@example.invalid` billing emails and synthetic addresses, and remain pending with no payment captured. The local records are preserved for inspection.

The additional coverage completes the adjacent inside password-length boundaries and the speaker pricing decision table. It also exercises credential replacement, cart merging, checkout error recovery, order ownership and cancellation. Stage 7 order tests use unique `qa-stage7-order-...@example.invalid` billing emails and the same offline safety checks. Created orders remain unpaid, including the explicitly cancelled order.

To recreate the test dependencies, use Python 3.14, Chrome, Node.js, npm and Java.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
```

On another workstation, provision a separate [nopCommerce installation](https://github.com/nopSolutions/nopCommerce/releases/tag/release-5.00.2) with English sample data and the default theme on the same loopback URL. Start it independently before using the test runner. ChromeDriver needs to be available locally before starting the tests.

See the [108 test cases](docs/TEST_CASES.md), [requirements matrix](docs/traceability.md), [installation findings](docs/installation.md) and [project progress](docs/PROGRESS.md).
