# Test plan: ShopLite

| | |
|---|---|
| Version | 1.0 |
| Author | Harshavardhana Reddy H |
| System under test | ShopLite demo shop (web UI and REST API) |

## 1. Objective
Show that the main shopping journeys (login, browse, cart, checkout) and the REST API behave correctly, find defects early, and make every release check repeatable in CI.

## 2. Scope
**In scope:** login and logout, access control on protected pages, product catalogue, cart (add, quantity, total, remove), checkout validation and confirmation, API authentication, products and cart endpoints (status codes, schema, validation, response time).
**Out of scope:** performance and load testing, penetration testing, cross-browser and mobile testing, payment integration.

## 3. Test approach
| Level | Tool | What |
|---|---|---|
| UI end to end | Playwright (Chromium) | user journeys through the browser |
| API | requests | contract, status codes, validation, auth |
| Regression | Pytest in GitHub Actions | whole suite on every push and pull request |

Techniques: equivalence partitioning (valid, invalid and locked users), boundary values (quantity 0, -1, 1), negative testing (missing fields, bad tokens, unknown ids), state-based checks (cart after add and remove).

## 4. Environment
Python 3.12, Chromium via Playwright, Flask demo app started on a free local port by the test fixtures. CI: GitHub Actions, ubuntu-latest.

## 5. Entry and exit criteria
- **Entry:** the app starts and `/health` returns 200.
- **Exit:** all tests pass except documented open defects (marked `known_bug`), no Critical or High defects open without a decision.

## 6. Risks
| Risk | Mitigation |
|---|---|
| Flaky UI tests | stable `data-test` locators, auto-waiting assertions, isolated state per test |
| Test order dependency | state reset before every test |
| Defect fixed but marker forgotten | strict xfail fails the run when a known bug starts passing |

## 7. Deliverables
Automated suite, HTML and JUnit reports, bug reports ([BUG_REPORTS.md](BUG_REPORTS.md)), this plan.

## 8. Results (latest run)
49 tests: 23 UI and 26 API. Defects on: 43 passed, 6 expected failures (5 distinct defects). Defects off: 49 passed.
