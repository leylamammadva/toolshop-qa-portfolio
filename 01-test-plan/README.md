# Test Plan: Toolshop (Practice Software Testing)

## 1. Introduction
This document describes the test approach for Toolshop, a demo
e-commerce web application with a REST API backend. The goal is to
verify the core customer journey (browse, cart, checkout) and identify
functional defects before release.

## 2. Objectives
- Verify that a customer can search, select and purchase a product.
- Verify that the UI and the API behave consistently.
- Identify, document and prioritise defects.
- ★ (add one objective of your own)

## 3. Scope
**In scope:** authentication, product catalog (search, filter, sort),
cart, checkout, customer account, REST API (users, products, carts,
invoices).
**Out of scope:** performance and load testing, security penetration
testing, mobile app, ★ (add what else you will exclude and why).

## 4. Test Approach
| Level | Type | Tool | Environment |
|---|---|---|---|
| Manual | Exploratory + scripted | Browser, DevTools | Stable and bug version |
| API | Functional | Postman | Stable version |
| Automation | UI end-to-end | Playwright + Python + pytest | Stable version |

Risk-based prioritisation: modules that affect revenue (checkout, cart,
authentication) are tested first and most deeply.

## 5. Test Environment
- Stable: https://practicesoftwaretesting.com
- Buggy: https://with-bugs.practicesoftwaretesting.com
- API docs (Swagger): https://api.practicesoftwaretesting.com/api/documentation
- Browsers: ★ (e.g. Chrome latest, Firefox latest)
- OS: ★ (your OS)

## 6. Test Data
Public demo accounts are used (customer@practicesoftwaretesting.com).
No real personal data is entered. ★ (add: how you create new test users)

## 7. Entry and Exit Criteria
**Entry:** test environment reachable, test accounts working.
**Exit:** all high-risk test cases executed, ★ % passed, no open
Critical defects, all defects documented.

## 8. Risks and Assumptions
- The environment is public and shared; data may change unexpectedly.
- The application may be reset or updated without notice.
- ★ (add one more risk and how you mitigate it)

## 9. Deliverables
Test plan, test cases, bug reports, Postman collection,
automated test suite with CI.
