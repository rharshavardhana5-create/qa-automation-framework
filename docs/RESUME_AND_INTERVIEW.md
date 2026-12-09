# Resume bullets, interview answers and demo script

## Resume bullets (pick 2 or 3)
- Built a Playwright + Pytest automation framework with 49 automated tests (23 UI, 26 API) using the Page Object Model, fixtures and data-driven tests; a full run takes under a minute.
- Found and documented 5 defects (wrong cart total, username enumeration, missing input validation, wrong HTTP status codes) with reproducible bug reports and automated regression tests.
- Set up GitHub Actions to run the suite on every push with HTML and JUnit reports, and a matrix job that proves each defect is detectable (defects on vs off).
- Wrote a test plan covering scope, approach, risks and entry and exit criteria.

Project line: **QA Automation Framework** | Python, Pytest, Playwright, REST API testing, GitHub Actions | github.com/rharshavardhana5-create/qa-automation-framework

## Likely interview questions
1. **What is the Page Object Model and why use it?**
   One class per page that holds its locators and actions. When the UI changes you fix one place instead of every test, and tests read like user steps.
2. **How do you avoid flaky tests?**
   No fixed sleeps: I use Playwright's auto-waiting `expect` assertions, stable `data-test` locators, a fresh browser context per test and a state reset before each test.
3. **What did you do about bugs you could not fix?**
   I wrote the test for the correct behaviour and marked it a strict `xfail` with the bug id. The suite stays green but the bug stays visible, and if someone fixes it the strict mode fails the run so the marker gets removed.
4. **Which bug was most serious?**
   BUG-001 and BUG-003: the API cart total ignored quantity and accepted negative quantities, which affects what customers are charged.
5. **How do you decide what to automate?**
   Stable, repeated, high-value paths (login, cart, checkout, API contracts). Exploratory and visual checks stay manual.
6. **UI test or API test, which do you prefer?**
   API tests for logic and validation because they are faster and less flaky, a few UI tests for the critical journeys.

## 60 second demo script
1. (5 s) "This is a Playwright and Pytest framework testing a demo shop, with UI and API tests."
2. (10 s) Run `pytest` and show 43 passed and 6 expected failures.
3. (15 s) Open `docs/BUG_REPORTS.md`, point at BUG-001: "The API ignores quantity, here is the failing test."
4. (15 s) Run `set SHOPLITE_DEFECTS=0` then `pytest`: all 49 pass. "That proves the failures were real defects."
5. (15 s) Show the GitHub Actions run, the HTML report and the page objects folder.
