# Test cases: Shopping cart

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-CART-01 Add a product to the cart

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open a product.
2. Press 'Add to cart'.

**Expected result:** The cart icon appears with quantity 1.

**Automated by:**

- `ui-tests/test_cart_and_checkout.py::test_adding_a_product_shows_the_cart_with_one_item`
- `api-tests/test_cart.py::test_adding_a_product_puts_it_in_the_cart`

## TC-CART-02 Add several units at once

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Set the quantity to 2.
2. Press 'Add to cart'.

**Expected result:** The cart page shows quantity 2 and the matching total.

**Automated by:**

- `ui-tests/test_cart_and_checkout.py::test_cart_page_lists_the_product_and_its_total`

## TC-CART-03 Adding the same product twice

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Add the same product twice.

**Expected result:** One cart line with the quantity added up.

**Automated by:**

- `api-tests/test_cart.py::test_adding_the_same_product_twice_adds_up_the_quantity`

## TC-CART-04 Change the quantity

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A product in the cart

**Steps**

1. Open the cart.
2. Change the quantity to 3.

**Expected result:** The line price and the cart total are recalculated.

**Automated by:**

- `ui-tests/test_cart_and_checkout.py::test_changing_the_quantity_updates_the_total`
- `api-tests/test_cart.py::test_quantity_can_be_set_to_an_exact_value`

## TC-CART-05 Remove a product

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A product in the cart

**Steps**

1. Remove the product from the cart.

**Expected result:** The cart is empty.

**Automated by:**

- `api-tests/test_cart.py::test_a_product_can_be_removed`

## TC-CART-06 Cart shows the catalogue price

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Compare the price in the cart with the price in the catalogue.

**Expected result:** They are equal.

**Automated by:**

- `api-tests/test_cart.py::test_cart_shows_the_catalogue_price_of_each_product`
- `ui-tests/test_cart_and_checkout.py::test_product_page_shows_the_catalogue_price`

## TC-CART-07 Invalid quantities

**Priority:** P1 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** An empty cart

**Steps**

1. Add a product with quantity 0, -1, 'abc' and 1.5.

**Expected result:** Each request is rejected with 422 and the cart stays empty.

**Automated by:**

- `api-tests/test_cart.py::test_invalid_quantities_are_rejected_and_the_cart_stays_empty`
- `api-tests/test_cart.py::test_invalid_quantity_returns_a_validation_error`

## TC-CART-08 Unknown product or cart

**Priority:** P3 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Add an unknown product id.
2. Open an unknown cart id.

**Expected result:** Rejected / 404.

**Automated by:**

- `api-tests/test_cart.py::test_unknown_product_cannot_be_added`
- `api-tests/test_cart.py::test_unknown_cart_returns_404`

## TC-CART-09 Cart survives a reload

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A product in the cart

**Steps**

1. Reload the page.

**Expected result:** The cart still holds the product.

**Automated by:**

- `ui-tests/test_cart_and_checkout.py::test_cart_survives_a_page_reload`

## TC-CART-10 Maximum quantity

**Priority:** P3 · **Type:** Boundary · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Increase the quantity with the + button many times.
2. Type a very large number.

**Expected result:** (to confirm during execution) A sensible limit or message.
