# QA Automation Framework (Playwright + Pytest)

[![tests](https://github.com/rharshavardhana5-create/qa-automation-framework/actions/workflows/tests.yml/badge.svg)](https://github.com/rharshavardhana5-create/qa-automation-framework/actions)

An end-to-end test automation framework with **UI tests (Playwright)** and **API tests (requests)** in one Pytest suite, run in CI on every push. It tests **ShopLite**, a small demo web shop bundled in this repo, so everything runs offline with one command and always behaves the same.

**49 automated tests (23 UI, 26 API) | 5 documented defects found | runs in under a minute**

## Why the demo shop has bugs

ShopLite has **5 seeded defects** (see [`docs/BUG_REPORTS.md`](docs/BUG_REPORTS.md)) so the suite has real work to do.
Tests for those defects assert the *correct* behaviour and are marked `@known_bug("BUG-00X")` (a strict `xfail`):

- while the bug is open the test is reported as an **expected failure**;
- when the bug is fixed the test would pass, strict mode turns that into a failure, and you must remove the marker.

CI runs the suite twice: with the defects **on** (43 pass, 6 expected failures) and **off** (all 49 pass). That proves each defect is a real, detectable one.

## Quick start (Windows cmd)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
pytest
```

On macOS or Linux, activate with `source .venv/bin/activate`.

Useful options:

```
pytest -m api                       # API tests only
pytest -m ui                        # UI tests only
pytest -k checkout                  # tests matching a name
pytest --html=reports/report.html --self-contained-html     # HTML report
set HEADED=1                        # watch the browser (PowerShell: $env:HEADED=1)
set SHOPLITE_DEFECTS=0              # fixed app: all 49 tests pass
pytest -m public                    # examples against public sites (needs internet)
python -m demo_app.app              # run the shop yourself at http://127.0.0.1:5000
```

## What is in the suite

| Area | Tests | Examples |
|---|---|---|
| Login (UI) | 11 | valid and invalid credentials, locked user, required fields, protected-page redirects, logout |
| Cart (UI) | 9 | badge count, quantity, totals for every product, multi-item totals, remove item |
| Checkout (UI) | 3 | happy path with order number, name validation, postcode validation |
| Auth (API) | 10 | token, status codes (200, 400, 401, 423), invalid tokens, username enumeration |
| Products (API) | 7 | schema and types, single product, 404, response time under 1 s |
| Cart (API) | 9 | add (201), totals, quantity rules, unknown product, delete |

## How it is built

```
demo_app/       ShopLite: Flask UI and REST API (the system under test)
framework/
  api_client.py       small wrapper over requests
  pages/              Page Object Model: one class per page, locators in one place
tests/
  conftest.py         fixtures: server, browser, page, logged-in page, API client, reset, screenshot on failure
  helpers.py          known_bug() marker
  ui/ api/ public/    test modules
docs/                 test plan, bug reports, resume bullets, interview answers, demo script
.github/workflows/    CI: matrix run with defects on and off, uploads HTML and JUnit reports
```

Design choices:
- **Page Object Model** with stable `data-test` locators, never brittle CSS paths.
- **Fixtures** start the app on a free port, share one browser per run and give each test a fresh context, so tests are independent.
- **State reset** before every test (`/api/_reset`) so test order does not matter.
- **Data-driven tests** with `parametrize` for credentials, prices, quantities and protected paths.
- **Auto-waiting assertions** (`expect(...)`) instead of sleeps, to avoid flaky tests.
- **Screenshot on failure** saved to `reports/screenshots/`.
- **`BASE_URL`** environment variable runs the same suite against another deployment.

## Test against a public site

`tests/public/` has two examples against [saucedemo.com](https://www.saucedemo.com) and [jsonplaceholder](https://jsonplaceholder.typicode.com). They need internet, so they are skipped by default. Run them with `pytest -m public`.

## Limitations

- The system under test is a small demo app, not a production system.
- Chromium only, no cross-browser matrix and no visual regression tests.
- Load and security testing are out of scope (see the test plan).
