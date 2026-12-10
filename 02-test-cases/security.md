# Test cases: Security QA

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-SEC-01 Anonymous users cannot read protected data

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Call /users, /users/me, /invoices, /favorites and /reports/* without a token.

**Expected result:** 401 for each.

**Automated by:**

- `security-tests/test_access_control.py::test_anonymous_users_cannot_read_protected_data`

## TC-SEC-02 Customers cannot use administrator reads

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A customer token

**Steps**

1. Call /users and /reports/* with a customer token.

**Expected result:** 403 for each.

**Automated by:**

- `security-tests/test_access_control.py::test_customers_cannot_use_administrator_reads`

## TC-SEC-03 A customer cannot read another customer's profile (BOLA)

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** Two customers

**Steps**

1. As customer B, request /users/{id of A}.

**Expected result:** 403 or 404 and no data of A.

**Automated by:**

- `security-tests/test_access_control.py::test_customer_cannot_read_another_customers_profile`
- `security-tests/test_access_control.py::test_customer_can_read_their_own_profile`

## TC-SEC-04 A customer cannot read another customer's invoice (BOLA)

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** Two customers; A has an invoice

**Steps**

1. As customer B, request /invoices/{id of A's invoice}.
2. Compare the invoice lists of A and B.

**Expected result:** 403 or 404; lists are disjoint.

**Automated by:**

- `security-tests/test_access_control.py::test_customer_cannot_read_another_customers_invoice`
- `security-tests/test_access_control.py::test_invoice_list_contains_only_the_callers_invoices`

## TC-SEC-05 Catalogue write endpoints require authorization

**Priority:** P1 · **Type:** Security · **Status:** Automated: known defect BUG-003 · **Defect:** [BUG-003](../03-bug-reports/BUG-003.md)

**Precondition:** None

**Steps**

1. Send an EMPTY POST to /brands, /categories and /products with no token and with a customer token.

**Expected result:** 401 or 403 before any validation message.

**Automated by:**

- `security-tests/test_access_control.py::test_anonymous_users_cannot_reach_catalogue_write_endpoints`
- `security-tests/test_access_control.py::test_customers_cannot_create_catalogue_entries`

## TC-SEC-06 A token with a modified payload is rejected

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A customer token

**Steps**

1. Change the role claim to 'admin' and keep the old signature.
2. Call /users.

**Expected result:** 401 or 403.

**Automated by:**

- `security-tests/test_authentication.py::test_token_with_a_modified_payload_is_rejected`

## TC-SEC-07 An unsigned token is rejected

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A customer token

**Steps**

1. Build a token with 'alg: none'.
2. Call /users/me.

**Expected result:** 401.

**Automated by:**

- `security-tests/test_authentication.py::test_unsigned_token_is_rejected`

## TC-SEC-08 Registration ignores role fields

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Register with extra fields role=admin and is_admin=true.
2. Sign in and read the role claim.

**Expected result:** The role is 'user'; admin endpoints stay forbidden.

**Automated by:**

- `security-tests/test_authentication.py::test_registration_ignores_attempts_to_choose_a_role`

## TC-SEC-09 Logout invalidates the token

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A signed-in customer

**Steps**

1. Call /users/logout.
2. Reuse the same token on /users/me.

**Expected result:** 401.

**Automated by:**

- `security-tests/test_authentication.py::test_logout_invalidates_the_token`

## TC-SEC-10 Changing the password needs the current password

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A signed-in customer

**Steps**

1. Send a password change with a wrong current password.

**Expected result:** Rejected.

**Automated by:**

- `security-tests/test_authentication.py::test_changing_the_password_requires_the_current_password`

## TC-SEC-11 Password reset does not reveal which accounts exist

**Priority:** P2 · **Type:** Security · **Status:** Automated: known defect BUG-004 · **Defect:** [BUG-004](../03-bug-reports/BUG-004.md)

**Precondition:** One known and one unknown e-mail

**Steps**

1. Request a reset for both and compare the answers.

**Expected result:** Identical status and message.

**Automated by:**

- `security-tests/test_authentication.py::test_forgot_password_does_not_reveal_which_accounts_exist`

## TC-SEC-12 Hostile search input does not break the API

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Search for a quote-based injection string, a script tag, a null byte and a 2,000-character string.

**Expected result:** No 5xx, no stack trace or SQL error text, and the boolean injection does not return every product.

**Automated by:**

- `security-tests/test_input_and_errors.py::test_search_handles_hostile_input_without_server_errors`
- `security-tests/test_input_and_errors.py::test_search_does_not_return_every_product_for_a_boolean_injection`

## TC-SEC-13 Errors do not leak internals

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Send malformed JSON.
2. Open an unknown route.
3. Register with a 5,000-character name.

**Expected result:** Clean 4xx answers without file paths or stack traces.

**Automated by:**

- `security-tests/test_input_and_errors.py::test_malformed_json_gets_a_client_error_without_internals`
- `security-tests/test_input_and_errors.py::test_unknown_route_does_not_leak_internals`
- `security-tests/test_input_and_errors.py::test_oversized_name_is_rejected_cleanly`

## TC-SEC-14 Plain HTTP is redirected to HTTPS

**Priority:** P2 · **Type:** Security · **Status:** Automated: known defect BUG-005 · **Defect:** [BUG-005](../03-bug-reports/BUG-005.md)

**Precondition:** None

**Steps**

1. Request the API and the web application over http://.

**Expected result:** A redirect to https:// for both.

**Automated by:**

- `security-tests/test_transport_and_headers.py::test_api_redirects_plain_http_to_https`
- `security-tests/test_transport_and_headers.py::test_web_application_redirects_plain_http_to_https`

## TC-SEC-15 Security headers are present

**Priority:** P2 · **Type:** Security · **Status:** Automated: known defect BUG-006 · **Defect:** [BUG-006](../03-bug-reports/BUG-006.md)

**Precondition:** None

**Steps**

1. Read the response headers of the API and of the web application.

**Expected result:** HSTS and X-Content-Type-Options on both; CSP and X-Frame-Options on the web application.

**Automated by:**

- `security-tests/test_transport_and_headers.py::test_api_sends_basic_security_headers`
- `security-tests/test_transport_and_headers.py::test_web_application_sends_security_headers`

## TC-SEC-16 The server does not disclose its version

**Priority:** P3 · **Type:** Security · **Status:** Automated: known defect BUG-007 · **Defect:** [BUG-007](../03-bug-reports/BUG-007.md)

**Precondition:** None

**Steps**

1. Read the Server and X-Powered-By headers.

**Expected result:** No version numbers.

**Automated by:**

- `security-tests/test_transport_and_headers.py::test_api_does_not_disclose_the_server_version`
- `security-tests/test_transport_and_headers.py::test_api_does_not_expose_the_technology_stack_in_x_powered_by`

## TC-SEC-17 Search text is not executed as markup (reflected XSS)

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Search for a string that contains an image tag with an onerror handler.

**Expected result:** The text is shown as plain text; no script runs.

**Automated by:**

- `ui-tests/test_ui_security.py::test_search_text_is_not_executed_as_markup`

## TC-SEC-18 A stored name is not executed as markup (stored XSS)

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Register with a first name that contains markup.
2. Sign in and open the profile.

**Expected result:** The name is shown as plain text; no script runs.

**Automated by:**

- `ui-tests/test_ui_security.py::test_stored_profile_name_is_not_executed_as_markup`

## TC-SEC-19 The password field masks input

**Priority:** P3 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Inspect the password input on the login page.

**Expected result:** type="password".

**Automated by:**

- `ui-tests/test_ui_security.py::test_password_field_masks_input`

## TC-SEC-20 The access token is not readable by page scripts

**Priority:** P3 · **Type:** Security · **Status:** Automated: observation OBS-001 · **Defect:** [OBS-001](../03-bug-reports/OBS-001.md)

**Precondition:** A signed-in customer

**Steps**

1. Inspect local and session storage in the browser.

**Expected result:** No bearer token in web storage (it would be stolen by any XSS).

**Automated by:**

- `ui-tests/test_ui_security.py::test_access_token_is_not_readable_by_page_scripts`

## TC-SEC-21 Brute-force protection (observed, not attacked)

**Priority:** P2 · **Type:** Security · **Status:** Observed: OBS-003 · **Defect:** [OBS-003](../03-bug-reports/OBS-003.md)

**Precondition:** None

**Steps**

1. Do NOT script repeated logins. Record any lockout that is met during normal testing.

**Expected result:** Repeated failures lock the account (observed: HTTP 423 'Account locked, too many failed attempts').
