# Test Plan: Toolshop (Practice Software Testing)

| | |
|---|---|
| **Application under test** | Toolshop, a demo e-commerce web application with a REST API (v5.0 at the time of writing) |
| **Author** | Leyla Mammadova |
| **Date** | 2026-12-10 |
| **Status** | Active. Updated whenever scope or findings change. |

## 1. Introduction
This plan describes how the Toolshop application is tested: what is covered, how, with which tools, and when testing is considered finished. The application is a public practice target built for testers, so it is safe to test, but it is also **shared**, which shapes several decisions below.

## 2. Objectives
1. Verify that a customer can find, select and buy a product (browse, search, cart, checkout).
2. Verify that the user interface and the REST API behave consistently.
3. Verify that customer data and administrative functions are protected (security QA, see section 3 and `04-security-qa/`).
4. Identify, document and prioritise defects with enough evidence to reproduce them.
5. Leave behind an automated regression suite that anyone can run with one command.

## 3. Scope

**In scope**

| Area | Functional (manual + automated) | Security |
|---|---|---|
| Authentication and account | registration, login, token, password policy | brute-force protection, user enumeration, token tampering, logout, mass assignment |
| Product catalogue | list, pagination, sort, search, filters, details | injection and XSS through search |
| Cart | create, add, change quantity, remove | input validation |
| Checkout and invoices | address, payment methods, totals, invoice list | access to other customers' invoices (BOLA) |
| Administration | n/a (no admin account) | whether write endpoints are protected |
| Not covered | favourites, profile editing, contact form, language switch, comparison, accessibility, responsive layout | n/a |
| Transport and headers | n/a | HTTPS, security headers, information disclosure |

**Out of scope, and why**

| Item | Reason |
|---|---|
| Performance and load testing | The environment is shared; load would affect other testers. |
| Denial-of-service, brute-force loops, destructive tests | Same reason. Brute-force protection is checked by observation, not by attack. |
| Administrator functions | No administrator credentials; write endpoints are probed only with empty payloads. |
| Mobile app, payment-provider integration | Not part of the application delivered for testing. |
| The "with-bugs" deployment | It is an older version of the application (numeric ids, no `/carts`, a different registration format), so the suites do not run on it. |

## 4. Test Approach

| Level | Type | Tool | Folder |
|---|---|---|---|
| Test design | Scripted test cases with steps and expected results, each linked to an automated test | Markdown | `02-test-cases/` |
| API | Functional | pytest + requests | `api-tests/` |
| UI | End-to-end, page-object pattern | pytest + Playwright (Chromium) | `ui-tests/` |
| Security | Authorization, authentication, input handling, headers | pytest + requests, Playwright | `security-tests/`, `ui-tests/test_ui_security.py` |

**Why pytest instead of Postman.** The first draft of this plan listed Postman. The API checks were written in Python instead so that API, security and UI tests share one runner, one set of fixtures and one CI pipeline, and so that results are versioned as code.

**Risk-based prioritisation.** Modules that affect revenue or customer data come first and are tested deepest: checkout, cart, authentication, authorization.

**Known-defect handling.** A test that exposes a confirmed defect is marked `xfail` with the bug id in the reason. The suite stays green, and when the defect is fixed the test reports `XPASS`, which signals that the mark can be removed.

## 5. Test Environment
- Web application: https://practicesoftwaretesting.com
- API: https://api.practicesoftwaretesting.com (Swagger: `/api/documentation`)
- Browser: Chromium (Playwright), 1280x900, English
- OS: Windows 11 for development, Ubuntu for CI
- Python 3.11 to 3.14

## 6. Test Data
- **No real personal data is used.** Every user is synthetic (`@example.com`) and is created by the tests through the registration endpoint with a random strong password.
- Each test run creates a small number of customers and orders in the shared environment. Records cannot be deleted without administrator rights.
- The public demo account is **not** used: a shared account can be locked by other testers (it was found locked with HTTP 423 during testing, see `04-security-qa/`).
- Billing addresses come from the application's own address lookup, because checkout validates the address.

## 7. Entry and Exit Criteria
**Entry:** both URLs respond; the registration endpoint accepts a new user.

**Exit:**
- All test cases of priority P1 and P2 have been executed (all are automated).
- Every automated test passes, or is an `xfail` linked to a documented defect.
- No defect classified **Critical** is open without an agreed decision.
- All defects have a report with reproduction steps and evidence.

## 8. Risks and Assumptions

| Risk | Impact | Mitigation |
|---|---|---|
| The environment is public and shared; data changes while tests run | Flaky comparisons, for example list versus detail | No test assumes an exact product count; comparisons re-read once before failing. |
| The application can be reset or updated without notice | Selectors or messages change | Tests use the application's own `data-test` attributes and web-first assertions. |
| The network or the server fails transiently | False failures | Idempotent GET requests are retried once; a failure is investigated before it is reported as a defect. |
| A test can disturb other users (locked accounts, junk data) | Harm to a shared resource | Throwaway users only; no failed-login loops; empty payloads for write probes. |
| Misreading a client artefact as a product defect | False bug reports | Every suspected defect is reproduced with a clean client and a second request before it is written up. |

## 9. Deliverables
Test plan (this document), test cases, bug reports, security QA notes, automated API, UI and security suites, a traceability matrix, and a CI pipeline that publishes the test report.
