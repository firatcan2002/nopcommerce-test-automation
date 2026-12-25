# nopCommerce test automation

A Python, Selenium, and pytest suite for a local nopCommerce 5.00.2 store. It covers **108 UI scenarios** across seven modules and maps them to **69 project requirements**. All 108 passed in the recorded Windows headless run.

[Allure results](docs/images/allure-suites.png) · [Test cases](docs/TEST_CASES.md) · [Traceability matrix](docs/traceability.md) · [Five-test smoke run](#run-five-smoke-tests) · [Installation](docs/installation.md)

## Two scenarios to explore

| Scenario | What the test verifies | Source |
| --- | --- | --- |
| A guest signs in with a cart | The account has one laptop. The guest adds two of the same laptop and a phone. After login, the cart contains three laptops and one phone. | [TC106 · Cart merging](tests/test_extended.py#L206-L217) |
| A shopper changes the quantity | The sample store has a volume discount. Changing one speaker to two changes the cart total from USD 79.99 to USD 38.00. The test checks the subtotal, shipping, tax, and final amount. | [TC064 · Tier pricing](tests/test_shopping.py#L180-L190) |

For a case where the distinction between a requirement and observed behavior matters, see [TC102](tests/test_extended.py#L164-L171). The original cart line must survive a negative quantity. The wording of the warning is a separate regression check for this particular store.

nopCommerce is the independently developed third-party application under test. This repository contains the automation project and its documentation. The store distribution, its database, and its assets are obtained and configured separately.

## Test scope and results

The suite contains **108 uniquely identified test cases (TC001–TC108)** across seven test modules. Each case uses a fresh Chrome session. Synthetic customers and orders are created when required.

| Area | Test IDs | Cases |
| --- | --- | ---: |
| Storefront smoke | TC001–TC005 | 5 |
| Product search | TC006–TC013 | 8 |
| Catalog, filters and sorting | TC014–TC025 | 12 |
| Registration, login and sessions | TC026–TC045 | 20 |
| Cart, pricing and wishlist | TC046–TC070 | 25 |
| Checkout and offline orders | TC071–TC090 | 20 |
| Extended validation, authorization and state transitions | TC091–TC108 | 18 |
| **Total** | **TC001–TC108** | **108** |

### Recorded validation

These results come from the Stage 8.1 run on the configured Windows workstation. The two targeted runs and the full run are separate measurements.

| Run | Passed | Failed | Elapsed |
| --- | ---: | ---: | ---: |
| Initial targeted Headless | 17 | 5 | 181.74 s |
| Retried targeted Headless | 22 | 0 | 230.41 s |
| Full Headless | **108** | **0** | 846.76 s |
| Representative Slow (TC064) | 1 | 0 | 28.65 s |

The initial five order tests stopped at a safety check because the store process had an unexpected outbound HTTPS connection. The environment was corrected and the tests rerun. Both outcomes are documented in [PROGRESS.md](docs/PROGRESS.md). The table uses pytest timings. Allure displays the span of recorded test execution.

![Allure overview showing 108 passing cases](docs/images/allure-overview.png)

[View the Allure suite breakdown](docs/images/allure-suites.png). Both PNGs are screenshots of the recorded full Headless Allure report, limited to aggregate views and visually checked for personal information. Raw Allure results, executable HTML reports, browser screenshots and failure traces remain local.

## Test design

| Technique | Example coverage |
| --- | --- |
| Boundary Value Analysis (BVA) | Search minimum length; password lengths 5–7 and 63–65; MacBook quantity limits |
| Equivalence Partitioning (EP) | Valid, invalid, empty, duplicate and unauthorized inputs or identities |
| Decision Table Testing | One-unit price and three configured speaker price tiers |
| State Transition Testing | Password replacement, guest cart merge, checkout recovery and order cancellation |

The [test case catalog](docs/TEST_CASES.md) specifies the preconditions, expected outcomes and design technique of each case. The [requirements traceability matrix](docs/traceability.md) maps 69 project requirements to all 108 cases and distinguishes configuration-backed rules, sample data, project acceptance criteria and observed regression baselines.

## Architecture

```mermaid
flowchart TD
    T["pytest test modules · TC001–TC108"] --> F["conftest.py · browser and home fixtures"]
    F --> S["store_safety.py · fail-closed preflight"]
    S --> P["PowerShell · local database and socket checks"]
    F --> B["Chrome WebDriver · fresh session"]
    T --> O["Page Objects · pages/"]
    O --> C["BasePage · explicit waits and interactions"]
    C --> B
    B --> N["Local nopCommerce 5.00.2"]
    N --> D["Isolated PostgreSQL · nop_qa"]
    P --> D
    T --> R["Allure and pytest-html · results and failure evidence"]
```

| Component | Responsibility |
| --- | --- |
| `tests/test_*.py` | Scenarios, assertions, parameterization and stable case IDs |
| `tests/conftest.py`, `tests/store_safety.py` | Browser lifecycle, safety gate, failure evidence and Slow mode |
| `pages/base_page.py` | Explicit waits, interactions, notifications and monetary parsing |
| `pages/` | Page Objects for navigation, search, accounts, shopping and order flows |
| `scripts/` | Isolated store/database startup, safety verification and test execution |

The suite uses Python 3.14, Selenium 4.52.0, pytest 9.2.0, Page Object Model, Allure 2.46.2 CLI, allure-pytest 2.16.2, pytest-html 4.2.0, Chrome and PostgreSQL 18.4. Monetary assertions use `Decimal`.

## Getting started

The repository expects an already provisioned Windows x64 nopCommerce instance under `%LOCALAPPDATA%\NopSmoke`, with a separate PostgreSQL cluster, the English sample catalog and an account-specific DPAPI database secret. Follow the [installation and reconstruction guide](docs/installation.md) before running the suite on a fresh machine.

From the repository root, install the Python and report dependencies. Chrome, a compatible local ChromeDriver, Node.js/npm and Java are required.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
```

Start the provisioned store in a dedicated PowerShell terminal and keep it open.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Start-Store.ps1
```

Load the [local storefront](http://localhost:8090/). In a second terminal, verify the environment. For a first run, start with the [five smoke tests](#run-five-smoke-tests). For the full suite or a selected test, use the runner below after the safety check succeeds.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Assert-CheckoutSafety.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Headless
# Alternative modes
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Slow
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Run-Tests.ps1 -Test test_product_details
```

Slow mode highlights inspected elements for 0.7 seconds. The default runner replaces its current local Allure and pytest-html reports. For isolated report directories and a five-case demonstration, follow the [presentation guide](docs/PRESENTATION.md). Additional Stage 8.1 evidence is stored locally in `test-results/phase8-1-*/`, with source manifests and commit identifiers.

## Run five smoke tests

After [provisioning the local store](docs/installation.md), installing the dependencies, and starting the store as described above, open a second Windows PowerShell terminal in the repository root. Run the safety check first. Continue only if it prints `Local checkout safety verified.`

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\Assert-CheckoutSafety.ps1
if ($LASTEXITCODE -ne 0) { throw 'Store safety check failed.' }
.\.venv\Scripts\python.exe -m pytest -o "addopts=-ra --strict-markers" -m smoke --headless -v
```

The [five guest tests](tests/test_smoke.py) cover the homepage, featured products, product details, the login form, and an empty cart. Expect `5 passed` on a correctly configured store. This command overrides the default report options to preserve earlier reports. The [presentation guide in Turkish](docs/PRESENTATION.md) includes a version that writes separate HTML and Allure reports.

## Safety and limitations

- The shared session fixture gates browser setup on the isolated local store, its matching database sessions, Check / Money Order as the sole active payment method, disabled PayPal and specified email settings. Order confirmation and cancellation repeat the check.
- Chrome's proxy and offline Selenium Manager reduce external browser traffic. The store launcher separately configures process-local HTTP(S) proxy variables. **Firewall-level server network isolation and physical offline execution have not been verified.** The safety check observes established connections at its execution time.
- The suite relies on the local English sample catalog, configured quantity/password boundaries, price tiers and shipping rules. Synthetic database records persist between test runs.
- The documented reconstruction has been derived from the working installation and local evidence. A clean installation on a second computer has not been verified.
- The pass rate describes the recorded 108-case run. It does not establish a complete product specification, complete security coverage or a measured flakiness rate.

## Project documentation

- [Installation and reconstruction](docs/installation.md)
- [Test case catalog](docs/TEST_CASES.md)
- [Requirements traceability](docs/traceability.md)
- [Development and verification record](docs/PROGRESS.md)
- [Publication and licensing checklist](docs/publication.md)

## Third-party software and licensing

The original automation code and its associated documentation that the copyright holder is authorized to publish are available under the [MIT License](LICENSE). Copyright (c) 2026 Fırat Can.

[nopCommerce 5.00.2](https://github.com/nopSolutions/nopCommerce/releases/tag/release-5.00.2) is used as a separate application under test and is governed by its [upstream license](https://github.com/nopSolutions/nopCommerce/blob/release-5.00.2/LICENSE.md). Dependencies, third-party assets and third-party interface elements in report images retain their applicable rights and licenses. They are outside the project's MIT grant. See the [publication checklist](docs/publication.md).
