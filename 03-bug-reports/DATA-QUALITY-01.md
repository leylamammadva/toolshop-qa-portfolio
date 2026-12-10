# DATA-QUALITY-01: Products with a price of 0 or below were present

| | |
|---|---|
| **Type** | Observation (data quality, shared environment) |
| **Area** | Catalogue data |
| **Automated test** | `api-tests/test_products.py::test_every_product_has_a_positive_price` (`xfail`, non-strict) |
| **Test case** | TC-CAT-13 |

## What was observed
Sorting the catalogue by price ascending (`GET /products?sort=price,asc`) listed products priced `-50` and `0` first. They were named like `Hunt k0tdkzz` and belonged to a brand called "Changed". The catalogue held 53 products at the start of testing and 57 a few minutes later, so other people were creating products while this project ran. Later in the session those entries were gone, and the test started to pass (`XPASS`).

## Interpretation
The records look like leftovers from other testers' automated runs. Combined with BUG-003 (write endpoints reachable without authentication) it suggests that nothing prevents anybody from adding products, including ones with a non-positive price. This was **not** confirmed by creating such a product, because that would add junk to a shared environment.

## Recommendation
Reject `price <= 0` on the server when a product is created or updated, and test it.
