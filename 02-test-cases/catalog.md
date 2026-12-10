# Test cases: Product catalogue

Priority: P1 revenue/data critical, P2 important, P3 minor. Status is one of: *Automated: passing*, *Automated: known defect*, *Manual: not executed yet*. A case marked *(to confirm during execution)* has no observed result yet: the expectation is a hypothesis to be confirmed by running it.

## TC-CAT-01 Home page lists products

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open the home page.

**Expected result:** A grid of 9 products with names and prices is shown.

**Automated by:**

- `ui-tests/test_home_and_navigation.py::test_home_page_shows_the_product_grid`
- `ui-tests/test_home_and_navigation.py::test_every_product_card_shows_a_price`

## TC-CAT-02 Pagination

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open the home page.
2. Press 'next page'.

**Expected result:** A different set of products appears; no product is repeated across pages.

**Automated by:**

- `ui-tests/test_home_and_navigation.py::test_pagination_moves_to_a_different_set_of_products`
- `api-tests/test_products.py::test_pages_do_not_overlap`

## TC-CAT-03 Page beyond the last

**Priority:** P3 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Request page 9999 of the product list.

**Expected result:** An empty list, not an error.

**Automated by:**

- `api-tests/test_products.py::test_page_beyond_the_last_is_empty_not_an_error`

## TC-CAT-04 Sort by price, low to high and high to low

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Choose 'Price (Low - High)'.
2. Choose 'Price (High - Low)'.

**Expected result:** Prices are in ascending and descending order.

**Automated by:**

- `ui-tests/test_catalog.py::test_sort_by_price_low_to_high`
- `ui-tests/test_catalog.py::test_sort_by_price_high_to_low`
- `api-tests/test_products.py::test_sort_by_price_ascending`
- `api-tests/test_products.py::test_sort_by_price_descending`

## TC-CAT-05 Sort by name

**Priority:** P3 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Choose 'Name (A - Z)'.

**Expected result:** Names are in alphabetical order.

**Automated by:**

- `ui-tests/test_catalog.py::test_sort_by_name_a_to_z`
- `api-tests/test_products.py::test_sort_by_name_ascending`

## TC-CAT-06 Search finds relevant products

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Search for 'hammer'.

**Expected result:** The search term is shown, the result count is shown and the results are relevant.

**Automated by:**

- `ui-tests/test_catalog.py::test_search_shows_only_matching_products_and_the_term`
- `ui-tests/test_catalog.py::test_search_result_count_matches_the_number_of_cards`
- `api-tests/test_products.py::test_search_returns_only_relevant_products`

## TC-CAT-07 Search is not case sensitive

**Priority:** P3 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Search for 'hammer' and then 'HAMMER'.

**Expected result:** The same number of results.

**Automated by:**

- `api-tests/test_products.py::test_search_is_case_insensitive`

## TC-CAT-08 Search without a match

**Priority:** P2 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Search for a nonsense word.

**Expected result:** 'There are no products found.' is shown.

**Automated by:**

- `ui-tests/test_catalog.py::test_search_without_matches_says_so`
- `api-tests/test_products.py::test_search_without_matches_returns_an_empty_list`

## TC-CAT-09 Reset a search

**Priority:** P3 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** A search with no results

**Steps**

1. Press the reset button.

**Expected result:** The product grid returns.

**Automated by:**

- `ui-tests/test_catalog.py::test_search_can_be_reset`

## TC-CAT-10 Filter by price range, brand and category

**Priority:** P2 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Filter by price 1 to 10.
2. Filter by one brand.
3. Filter by one category.

**Expected result:** Only matching products are returned.

**Automated by:**

- `api-tests/test_products.py::test_price_range_filter_is_respected`
- `api-tests/test_products.py::test_brand_filter_returns_only_that_brand`
- `api-tests/test_brands_categories.py::test_filtering_by_a_sub_category_returns_only_its_products`
- `ui-tests/test_catalog.py::test_category_menu_filters_the_catalogue`

## TC-CAT-11 Product detail page

**Priority:** P1 · **Type:** Functional · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Click a product.

**Expected result:** The detail page shows the same name and price as the list.

**Automated by:**

- `ui-tests/test_catalog.py::test_clicking_a_product_opens_its_detail_page`
- `api-tests/test_products.py::test_product_details_match_the_list`

## TC-CAT-12 Unknown product

**Priority:** P3 · **Type:** Negative · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Open a product id that does not exist.

**Expected result:** 404 Not Found.

**Automated by:**

- `api-tests/test_products.py::test_unknown_product_returns_404`

## TC-CAT-13 Every product has a positive price

**Priority:** P2 · **Type:** Data quality · **Status:** Automated: passing

**Precondition:** None

**Steps**

1. Read all products and check their prices.

**Expected result:** No product has a price of zero or below.

**Automated by:**

- `api-tests/test_products.py::test_every_product_has_a_positive_price`

## TC-CAT-14 Sort by CO2 rating and the eco-friendly filter

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Sort by 'CO2 Rating (A - E)'.
2. Switch on the eco-friendly filter.

**Expected result:** (to confirm during execution) Products are ordered by rating; only eco-friendly products remain.

## TC-CAT-15 Rentals category

**Priority:** P3 · **Type:** Functional · **Status:** Manual: not executed yet

**Precondition:** None

**Steps**

1. Open the Rentals menu entry.

**Expected result:** (to confirm during execution) Only rental products are shown.
