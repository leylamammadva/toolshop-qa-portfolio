# Test cases: Checkout and invoices

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-CHK-01 Complete a purchase with cash on delivery

**Priority:** P1 · **Type:** End-to-end · **Status:** Automated: passing

**Precondition:** A signed-in customer with a valid address and a product in the cart

**Steps**

1. Open the cart and proceed.
2. Confirm the sign-in step.
3. Confirm the billing address.
4. Choose 'Cash on Delivery' and confirm twice (payment check, then order).

**Expected result:** 'Thanks for your order' with an invoice number; the invoice exists on the server with the right total.

**Automated by:**

- `ui-tests/test_cart_and_checkout.py::test_customer_can_complete_a_purchase_with_cash_on_delivery`

## TC-CHK-02 Checkout needs a signed-in customer

**Priority:** P1 · **Type:** Security · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Create an invoice without a token.

**Expected result:** 401 Unauthorized.

**Automated by:**

- `api-tests/test_checkout.py::test_checkout_requires_login`

## TC-CHK-03 Invoice total equals price times quantity

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Order 2 units of a product.
2. Read the invoice.

**Expected result:** Subtotal and total equal 2 x unit price.

**Automated by:**

- `api-tests/test_checkout.py::test_invoice_total_is_unit_price_times_quantity`

## TC-CHK-04 Invoice number and owner

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Place an order.

**Expected result:** The invoice number starts with INV- and the invoice belongs to the buyer.

**Automated by:**

- `api-tests/test_checkout.py::test_invoice_has_a_number_and_belongs_to_the_buyer`

## TC-CHK-05 New invoice status and lines

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open the invoice detail.

**Expected result:** Status AWAITING_FULFILLMENT; one line with product, quantity and unit price.

**Automated by:**

- `api-tests/test_checkout.py::test_new_invoice_awaits_fulfilment_and_lists_its_lines`

## TC-CHK-06 Invoice appears in the invoice list

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open 'My invoices'.

**Expected result:** The new invoice is listed.

**Automated by:**

- `api-tests/test_checkout.py::test_invoice_appears_in_the_buyers_invoice_list`

## TC-CHK-07 Billing address is stored as entered

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Order with a billing address.
2. Read the invoice.

**Expected result:** The address fields are identical.

**Automated by:**

- `api-tests/test_checkout.py::test_billing_address_is_stored_as_entered`

## TC-CHK-08 A non-existent address is rejected

**Priority:** P2 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Order with a city and postcode that do not match the country.

**Expected result:** Rejected with 422.

**Automated by:**

- `api-tests/test_checkout.py::test_address_that_does_not_exist_is_rejected`

## TC-CHK-09 Required checkout fields

**Priority:** P2 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Omit billing street, city, country, payment method and cart id, one at a time.

**Expected result:** Each omission is rejected (422).

**Automated by:**

- `api-tests/test_checkout.py::test_required_checkout_fields`

## TC-CHK-10 Unknown payment method

**Priority:** P3 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Order with the payment method 'bitcoin'.

**Expected result:** Rejected with 422.

**Automated by:**

- `api-tests/test_checkout.py::test_unknown_payment_method_is_rejected`

## TC-CHK-11 Credit card details are required

**Priority:** P2 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Check a credit-card payment with empty details.

**Expected result:** Rejected (422) naming the missing card number.

**Automated by:**

- `api-tests/test_checkout.py::test_credit_card_payment_needs_card_details`

## TC-CHK-12 Cash on delivery needs no details

**Priority:** P3 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Check a cash-on-delivery payment.

**Expected result:** Accepted.

**Automated by:**

- `api-tests/test_checkout.py::test_cash_on_delivery_needs_no_details`

## TC-CHK-13 A cart cannot be turned into two invoices

**Priority:** P1 · **Type:** Negative · **Status:** Automated: known defect BUG-002 · **Defect:** [BUG-002](../03-bug-reports/BUG-002.md)

**Precondition:** A cart that already has an invoice

**Steps**

1. Create a second invoice with the same cart id.

**Expected result:** Rejected, to avoid a duplicate order.

**Automated by:**

- `api-tests/test_checkout.py::test_a_cart_cannot_be_invoiced_twice`

## TC-CHK-14 Other payment methods in the browser

**Priority:** P2 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A signed-in customer

**Steps**

1. Complete checkout with Bank Transfer, Credit Card, Buy Now Pay Later and Gift Card, using valid details.

**Expected result:** (to confirm during execution) Each method completes or shows a clear validation message.

## TC-CHK-15 Download an invoice as PDF

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** A customer with an invoice

**Steps**

1. Open the invoice.
2. Download the PDF.

**Expected result:** (to confirm during execution) The PDF contains the same lines and total.

## TC-CHK-16 Browser back and forward during checkout

**Priority:** P3 · **Type:** Exploratory · **Status:** Manual: not executed yet

**Precondition:** A cart with a product

**Steps**

1. Move through the checkout steps and use the browser back and forward buttons.

**Expected result:** (to confirm during execution) No lost data and no duplicate order.
