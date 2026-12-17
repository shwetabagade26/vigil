# Vigil

[![Vigil CI](https://github.com/shwetabagade26/vigil/actions/workflows/vigil-ci.yml/badge.svg)](https://github.com/shwetabagade26/vigil/actions/workflows/vigil-ci.yml)

**Live Allure Test Report:** https://shwetabagade26.github.io/vigil/

**Vigil** is a modular Python test automation engine covering REST API contract validation and Playwright browser E2E flows, engineered for parallel execution (`pytest-xdist`) and automated Allure reporting via GitHub Actions.

## Architecture

```text
vigil/
├── vigil/
│   ├── config.py                  # Centralized .env-backed configuration
│   ├── http/transport.py          # Pooled Requests session + Allure latency/trace attachments
│   ├── services/                  # Domain API clients (ReservationService)
│   ├── contracts/                 # JSON Schema response contracts
│   ├── data/builders.py           # Dynamic test-data generators for parallel isolation
│   └── pages/                     # Playwright Page Object Models (Base, Auth, Catalog, Checkout)
├── suites/
│   ├── reservations/              # 12 REST API lifecycle, contract & access-control tests
│   └── storefront/                # 9 Playwright E2E checkout, sorting & auth tests
├── .github/workflows/vigil-ci.yml # Parallel CI pipeline + GitHub Pages Allure deployment
├── conftest.py                    # Session auth, isolated fixtures & failure screenshot hook
└── pytest.ini                     # Markers, test discovery & Allure output config
```

## Engineering Highlights

* **Parallel-safe test isolation:** Dynamic guest/date builders and function-scoped teardown fixtures eliminate shared-state collisions across `pytest-xdist` workers.
* **Contract-first API testing:** Enforces JSON Schema contracts, HTTP latency tracing, CRUD persistence, and negative auth/403 checks against `restful-booker.herokuapp.com`.
* **Auto-waiting Playwright POM:** Uses `data-test` locators, fresh `BrowserContext` isolation per test, and web-first `expect()` assertions across `saucedemo.com` with zero `time.sleep()` calls, plus automatic full-page failure screenshots attached to Allure.
* **Automated CI reporting:** Runs all 21 tests headlessly on every push and pull request, publishing historical Allure HTML reports to GitHub Pages even when a test fails.

## Local Setup & Execution

```bash
# 1. Create and activate a Python 3.11 virtual environment
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies and Playwright Chromium
python -m pip install -r requirements.txt
python -m playwright install chromium

# 3. Run suites
python -m pytest -m reservations          # 12 REST API tests
python -m pytest -m storefront            # 9 Playwright UI tests
python -m pytest -n auto                  # All 21 tests in parallel
```

To watch browser flows live locally, set `VIGIL_HEADLESS=false` and `VIGIL_SLOW_MO=500` in `.env` (and optionally `VIGIL_BROWSER_CHANNEL=msedge` on Windows machines that restrict unsigned Chromium binaries).