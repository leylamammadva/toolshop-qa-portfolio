# Security QA

Security testing of the Toolshop web application and API from a QA point of view: checking that the controls a tester can reasonably expect are present, reproducing what is missing, and writing it up so that a developer can fix it. This is **not** a penetration test: no exploitation, no brute force, no load, no administrator access.

## Rules of engagement

The application is a public practice target, but it is **shared with other learners**. These rules came out of that:

| Rule | Reason |
|---|---|
| Every test registers its own throwaway customer (`@example.com`, random strong password). | The shared demo account can be locked by anyone (see OBS-003). |
| Write endpoints are probed with an **empty payload** only. | A secure API answers 401/403 before it validates; a 422 proves the request got through, and nothing is created. |
| No loops of failed logins; lockout is documented from observation. | Avoid locking accounts or hammering a shared service. |
| No destructive calls (`DELETE`, `PUT`) against records that are not ours. | Other people use the same data. |
| Stay within the API's own limit (about 60 requests a minute, header `X-RateLimit-Limit`). | The client waits and retries on HTTP 429. |
| Payloads are the harmless textbook ones. XSS payloads only set a flag on `window`. | The aim is to see how the application behaves, not to cause harm. |

## Coverage against the OWASP API Security Top 10 (2023)

| # | Risk | What was checked | Result |
|---|---|---|---|
| API1 | Broken Object Level Authorization | Another customer's profile and invoice by id; invoice list isolation | Passed (TC-SEC-03, TC-SEC-04) |
| API2 | Broken Authentication | Token with a changed payload; unsigned (`alg: none`) token; garbage token; logout invalidates the token; change password needs the current password; password policy and leaked-password check; identical login errors; password-reset responses | Passed, except **BUG-004** (reset reveals which e-mails exist). Lockout after repeated failures was observed (OBS-003). |
| API3 | Broken Object Property Level Authorization | Registration with `role=admin`; password data in `/users/me` | Passed (TC-SEC-08; `test_me_does_not_expose_password_data`) |
| API4 | Unrestricted Resource Consumption | A 5,000-character field; a 2,000-character search. A rate limit of about 60 requests a minute exists. | Passed. Load testing is out of scope. |
| API5 | Broken Function Level Authorization | Administrator reads as a customer; catalogue writes without a token and as a customer | Reads passed. **BUG-003**: write endpoints are reachable without authentication or role. |
| API6 | Unrestricted Access to Sensitive Business Flows | Re-using a cart for several orders | **BUG-002** |
| API7 | Server-Side Request Forgery | Not tested: no feature that fetches a URL supplied by the user was found | n/a |
| API8 | Security Misconfiguration | HTTPS redirect; security headers; server version; error messages; CORS | **BUG-005**, **BUG-006**, **BUG-007**. A wildcard CORS origin was noted but is low risk for a bearer-token API. Errors did not leak internals. |
| API9 | Improper Inventory Management | An older deployment ("with-bugs") is published next to the current one | Noted. It exists on purpose for practice. |
| API10 | Unsafe Consumption of APIs | Not tested | n/a |

Browser side: reflected and stored XSS were tried through the search box and the profile name. In both cases the text was shown as plain text and no script ran (TC-SEC-17, TC-SEC-18). The access token sits in `localStorage` (OBS-001).

## Findings

| ID | Title | Severity |
|---|---|---|
| [BUG-003](../03-bug-reports/BUG-003.md) | Catalogue write endpoints do not check authentication or role | High |
| [BUG-002](../03-bug-reports/BUG-002.md) | The same cart can be turned into several invoices | High |
| [BUG-004](../03-bug-reports/BUG-004.md) | Password reset reveals which e-mail addresses are registered | Medium |
| [BUG-005](../03-bug-reports/BUG-005.md) | The web application answers over plain HTTP instead of redirecting | Medium |
| [BUG-006](../03-bug-reports/BUG-006.md) | Security response headers are missing | Medium |
| [BUG-001](../03-bug-reports/BUG-001.md) | Registration accepts an e-mail address without "@" | Medium |
| [BUG-007](../03-bug-reports/BUG-007.md) | The API discloses the web server name and version | Low |

## What went wrong, and what it taught

Testing a shared system has costs. These are the mistakes made during this project and what changed:

1. **A near-miss false bug report.** Invalid cart input appeared to return `404`. A clean re-test showed the API answers a correct `422` when the client sends `Accept: application/json`. The 404 only appeared because the first exploration script did not send that header. It is recorded as the much smaller BUG-008, and the rule became: *reproduce with a clean client before writing anything up.*
2. **A stray test record.** While exploring by hand, a valid-looking `POST /brands` without a token created a brand called "x" (see BUG-003). It cannot be deleted without administrator rights. Since then, write probes use empty payloads only.
3. **A locked shared account.** The public demo account was found locked after the first authentication tests (OBS-003). Since then, no test uses it.
4. **A silent 5-minute token expiry.** A 45-minute run exposed that session-wide tokens expire after five minutes, which first looked like random authorization failures. Customers now renew their token automatically.
5. **A hung request.** One test waited 43 minutes for a response. Every test now has a 90-second limit.
6. **Rate limiting.** Back-to-back runs hit HTTP 429. The client now waits for the time the server states and retries.

## Not covered

Authenticated administrator functionality, file upload and attachments, the live-chat and live-activity widgets, payment integrations, the mobile layout from a security view, and anything that needs load or an exploit. These are listed so that nobody reads the table above as a claim of full coverage.
