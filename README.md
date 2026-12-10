# Toolshop QA Portfolio

[![qa](https://github.com/leylamammadva/toolshop-qa-portfolio/actions/workflows/qa.yml/badge.svg)](https://github.com/leylamammadva/toolshop-qa-portfolio/actions/workflows/qa.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Playwright](https://img.shields.io/badge/UI-Playwright-45ba4b)

End-to-end quality assurance of an e-commerce application, with a focus on **security QA**: a test plan, manual test cases, an automated API, UI and security test suite, bug reports with evidence, and a CI pipeline.

The application under test is [Toolshop](https://practicesoftwaretesting.com), a public practice application built for testers. It has a web front end and a REST API.

## At a glance

| | |
|---|---|
| Manual test cases written | **85** in 6 modules (authentication, catalogue, cart, checkout, account/UI, security) |
| ...linked to an automated test | 68 |
| ...manual only, not executed yet | 17 (marked as such in each file) |
| Automated tests | **154**: 81 API, 44 security, 29 UI (Playwright, Chromium) |
| Tests that document a known defect (`xfail`) | 20 |
| Bug reports | **8** (2 High, 4 Medium, 2 Low), plus 4 observations and a list of rejected suspicions |
| CI | GitHub Actions on every push: traceability check and API/security tests, with HTML and JUnit reports as artifacts. The UI job runs on demand only (see Limitations). |

Every number above is produced by the repository itself: `python tools/check_traceability.py` counts the test cases and checks that each automated test they name really exists.

## What was found

| ID | Finding | Severity |
|---|---|---|
| [BUG-003](03-bug-reports/BUG-003.md) | Catalogue write endpoints do not check authentication or role | High |
| [BUG-002](03-bug-reports/BUG-002.md) | The same cart can be turned into several invoices (duplicate orders) | High |
| [BUG-004](03-bug-reports/BUG-004.md) | Password reset reveals which e-mail addresses are registered | Medium |
| [BUG-005](03-bug-reports/BUG-005.md) | The web application answers over plain HTTP instead of redirecting to HTTPS | Medium |
| [BUG-006](03-bug-reports/BUG-006.md) | Security response headers (HSTS, CSP, X-Frame-Options, nosniff) are missing | Medium |
| [BUG-001](03-bug-reports/BUG-001.md) | Registration accepts an e-mail address without "@" | Medium |
| [BUG-007](03-bug-reports/BUG-007.md) | The API discloses the web server name and version | Low |
| [BUG-008](03-bug-reports/BUG-008.md) | Validation errors are reported as 404 without a JSON `Accept` header | Low |

Things that were checked and **passed** are just as important: other customers' profiles and invoices cannot be read, tokens with a changed payload or no signature are rejected, registration ignores `role=admin`, logout invalidates the token, injection and XSS payloads do not break the application, and the password policy rejects weak and leaked passwords. The full picture is in [04-security-qa](04-security-qa/README.md), mapped to the OWASP API Security Top 10 (2023).

## Repository map

```
01-test-plan/        scope, approach, environment, data rules, risks, exit criteria
02-test-cases/       85 scripted test cases (steps, expected result, status, link to automation)
03-bug-reports/      8 bug reports, 4 observations, severity scale, rejected suspicions
04-security-qa/      rules of engagement, OWASP API Top 10 coverage, lessons learned
api-tests/           functional API tests (pytest + requests)
security-tests/      authorization, authentication, input handling, headers
ui-tests/            Playwright tests with page objects
common/              API client, test data, shared helpers, self-renewing customers
tools/               traceability checker
.github/workflows/   CI
```

## How it works

- **Known defects stay visible.** A test that exposes a confirmed defect is marked `xfail` with the bug id in its reason. The run stays green, and when the defect is fixed the test reports `XPASS` so the mark can be removed.
- **Safe on a shared system.** The application is shared with other learners, so every test registers its own throwaway customer, write endpoints are probed with empty payloads only, and nothing loops over failed logins. See the rules in [04-security-qa](04-security-qa/README.md).
- **Robust against a moving target.** No test assumes an exact number of products. The client waits and retries on HTTP 429 (limit of about 60 requests a minute), customer tokens renew themselves (they expire after five minutes), and every test has a 90-second limit.
- **Page objects and the application's own `data-test` attributes** keep the UI tests readable and stable.
- **Suspected defects are reproduced before they are reported.** One suspicion (cart errors returning 404) turned out to depend on a missing request header. It is recorded as a small, correct finding (BUG-008) instead of a wrong cart bug. See "Rejected" in [03-bug-reports](03-bug-reports/README.md).

## Run it

```bash
git clone https://github.com/leylamammadva/toolshop-qa-portfolio.git
cd toolshop-qa-portfolio
pip install -r requirements.txt
playwright install chromium

pytest api-tests security-tests          # about one minute, no browser needed
pytest ui-tests                          # about one minute, headless Chromium
pytest -m smoke                          # fast check that the environment is usable
pytest ui-tests --headed --slowmo 300    # watch the browser
python tools/check_traceability.py       # test cases <-> automated tests <-> bug reports
```

Reports: add `--html=reports/report.html --self-contained-html --junitxml=reports/junit.xml`.

To test another copy of the application, set `TOOLSHOP_UI_URL` and `TOOLSHOP_API_URL`.

## Limitations

- **The 17 manual-only test cases are written but not executed yet.** Cases whose expected result was not observed carry the note "(to confirm during execution)". They are a to-do list, not results.
- **The UI tests are not part of the automatic CI run.** The public web application is behind a Cloudflare bot challenge that blocks CI runners, so the UI job starts by hand only. The UI suite is run locally (28 passed, 1 expected failure at the last run) and can target a self-hosted copy through `TOOLSHOP_UI_URL` and `TOOLSHOP_API_URL`. No attempt is made to get around the bot protection.
- The environment is public and shared: results can differ over time, and a failure can be an outage or a rate limit. A failure is investigated before it is reported.
- Administrator functionality is not covered (there are no administrator credentials), and there is no load, penetration or accessibility testing beyond the few cases listed.
- The deployment called "with-bugs" is an older version of the application and is not used.
- Severity is judged as if the application were in production. Some behaviour, such as open write endpoints, may be intentional in a practice application.
