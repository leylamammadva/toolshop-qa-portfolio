# Test cases: Authentication and registration

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-AUTH-01 Register a customer with valid data

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open the registration page (or POST /users/register).
2. Enter valid personal data, an unused e-mail and a strong password.
3. Submit.

**Expected result:** Account is created (HTTP 201); the response contains the new id and e-mail and no password.

**Automated by:**

- `api-tests/test_auth.py::test_registration_returns_the_new_user_without_the_password`

## TC-AUTH-02 Registration enforces the password policy

**Priority:** P1 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Register with a password that is too short.
2. Repeat with no upper/lower case mix, with no digit, and with no symbol.

**Expected result:** Each attempt is rejected (422) and the message names the broken rule.

**Automated by:**

- `api-tests/test_auth.py::test_password_policy_is_enforced`

## TC-AUTH-03 Registration rejects a password found in a data leak

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Register with a well-known leaked password that otherwise satisfies the policy.

**Expected result:** Registration is rejected with a message about a data leak.

**Automated by:**

- `api-tests/test_auth.py::test_password_found_in_a_data_leak_is_rejected`

## TC-AUTH-04 Registration rejects a duplicate e-mail

**Priority:** P1 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** A registered user exists

**Steps**

1. Register again with the same e-mail.

**Expected result:** Rejected (409) with a message that the e-mail already exists.

**Automated by:**

- `api-tests/test_auth.py::test_duplicate_email_is_rejected`

## TC-AUTH-05 Required registration fields

**Priority:** P2 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Submit the form leaving out, one at a time: first name, last name, e-mail, password.

**Expected result:** Each omission is rejected (422) and names the missing field.

**Automated by:**

- `api-tests/test_auth.py::test_required_registration_fields`

## TC-AUTH-06 Registration rejects a malformed e-mail address

**Priority:** P2 · **Type:** Negative · **Status:** Automated: known defect BUG-001 · **Defect:** [BUG-001](../03-bug-reports/BUG-001.md)

**Precondition:** None

**Steps**

1. Register with an e-mail that has no '@' sign, for example 'no-at-sign-123'.

**Expected result:** Rejected with a validation message.

**Automated by:**

- `api-tests/test_auth.py::test_malformed_email_addresses_are_rejected`

## TC-AUTH-07 Sign in with valid credentials

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A registered customer

**Steps**

1. Open the login page.
2. Enter e-mail and password.
3. Press Login.

**Expected result:** The account page opens and the customer's name is shown in the menu.

**Automated by:**

- `ui-tests/test_login.py::test_customer_can_sign_in_and_sees_their_name`
- `api-tests/test_auth.py::test_registered_customer_can_log_in`

## TC-AUTH-08 Sign in with a wrong password

**Priority:** P1 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** A registered customer

**Steps**

1. Enter the correct e-mail and a wrong password.

**Expected result:** 'Invalid email or password' is shown; the user stays on the login page; no token is issued.

**Automated by:**

- `ui-tests/test_login.py::test_wrong_password_shows_an_error_and_stays_on_the_login_page`
- `api-tests/test_auth.py::test_wrong_password_is_rejected`

## TC-AUTH-09 The login error does not reveal whether an account exists

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Sign in with an unknown e-mail.
2. Sign in with a known e-mail and a wrong password.
3. Compare the messages and status codes.

**Expected result:** Both answers are identical.

**Automated by:**

- `ui-tests/test_login.py::test_error_message_does_not_reveal_whether_the_email_exists`
- `api-tests/test_auth.py::test_login_does_not_reveal_whether_the_account_exists`

## TC-AUTH-10 Login form validates empty input

**Priority:** P3 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Press Login without entering anything.

**Expected result:** 'Email is required' and a password message are shown.

**Automated by:**

- `ui-tests/test_login.py::test_empty_form_shows_required_field_messages`

## TC-AUTH-11 Sign out

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A signed-in customer

**Steps**

1. Open the user menu.
2. Choose Sign out.

**Expected result:** The customer is signed out and the 'Sign in' link is shown.

**Automated by:**

- `ui-tests/test_login.py::test_customer_can_sign_out`

## TC-AUTH-12 Account page needs a signed-in user

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** Not signed in

**Steps**

1. Open /account directly.

**Expected result:** The user is sent to the login page.

**Automated by:**

- `ui-tests/test_login.py::test_account_page_is_not_available_when_signed_out`

## TC-AUTH-13 Access token is short-lived

**Priority:** P2 · **Type:** Security · **Status:** Automated: passing

**Precondition:** A signed-in customer

**Steps**

1. Decode the token and compare the issue and expiry times.

**Expected result:** The lifetime is at most one hour (observed: 5 minutes).

**Automated by:**

- `api-tests/test_auth.py::test_token_is_a_short_lived_jwt_for_a_customer`

## TC-AUTH-14 Forgot-password flow

**Priority:** P2 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A registered customer

**Steps**

1. Open 'Forgot your password?'.
2. Enter the e-mail.
3. Submit.

**Expected result:** (to confirm during execution) A success message is shown.
