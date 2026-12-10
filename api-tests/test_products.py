"""Product catalogue: listing, pagination, sorting, search, filters, details.

The shared environment changes while tests run (other people create products), so no test
assumes an exact number of products.
"""

import jsonschema
import pytest

PRODUCT_SCHEMA = {
    "type": "object",
    "required": ["id", "name", "price", "brand", "category", "in_stock"],
    "properties": {
        "id": {"type": "string"},
        "name": {"type": "string", "minLength": 1},
        "price": {"type": "number"},
        "in_stock": {"type": "boolean"},
        "brand": {"type": "object", "required": ["id", "name"]},
        "category": {"type": "object", "required": ["id", "name"]},
    },
}


def products(api, **params):
    response = api.get("/products", params=params, token=None)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.smoke
@pytest.mark.api
def test_list_returns_paginated_structure(api):
    body = products(api, page=1)
    for key in ("current_page", "data", "last_page", "per_page", "total"):
        assert key in body, f"missing '{key}' in the list response"
    assert body["current_page"] == 1
    assert 0 < len(body["data"]) <= body["per_page"]


@pytest.mark.api
def test_every_listed_product_matches_the_schema(api):
    for product in products(api, page=1)["data"]:
        jsonschema.validate(product, PRODUCT_SCHEMA)


@pytest.mark.api
def test_pages_do_not_overlap(api):
    first = {p["id"] for p in products(api, page=1)["data"]}
    second = {p["id"] for p in products(api, page=2)["data"]}
    assert first and second
    assert first.isdisjoint(second), "the same product appears on two pages"


@pytest.mark.api
def test_page_beyond_the_last_is_empty_not_an_error(api):
    body = products(api, page=9999)
    assert body["data"] == []


@pytest.mark.api
def test_sort_by_price_ascending(api):
    prices = [p["price"] for p in products(api, sort="price,asc", page=1)["data"]]
    assert prices == sorted(prices)


@pytest.mark.api
def test_sort_by_price_descending(api):
    prices = [p["price"] for p in products(api, sort="price,desc", page=1)["data"]]
    assert prices == sorted(prices, reverse=True)


@pytest.mark.api
def test_sort_by_name_ascending(api):
    names = [p["name"].lower() for p in products(api, sort="name,asc", page=1)["data"]]
    assert names == sorted(names)


@pytest.mark.api
def test_search_returns_only_relevant_products(api):
    response = api.get("/products/search", params={"q": "hammer"}, token=None)
    assert response.status_code == 200
    results = response.json()["data"]
    assert results, "searching for 'hammer' returned nothing"
    for product in results:
        text = f"{product['name']} {product.get('description', '')}".lower()
        assert "hammer" in text, f"irrelevant result: {product['name']}"


@pytest.mark.api
def test_search_is_case_insensitive(api):
    lower = api.get("/products/search", params={"q": "hammer"}, token=None).json()["total"]
    upper = api.get("/products/search", params={"q": "HAMMER"}, token=None).json()["total"]
    assert lower == upper


@pytest.mark.api
def test_search_without_matches_returns_an_empty_list(api):
    response = api.get("/products/search", params={"q": "zzzzqqqqxxxx"}, token=None)
    assert response.status_code == 200
    assert response.json()["data"] == []


@pytest.mark.api
def test_price_range_filter_is_respected(api):
    body = products(api, between="price,1,10")
    assert body["data"], "no products between 1 and 10"
    for product in body["data"]:
        assert 1 <= product["price"] <= 10, f"{product['name']} costs {product['price']}"


@pytest.mark.api
def test_brand_filter_returns_only_that_brand(api):
    brand = api.get("/brands", token=None).json()[0]
    body = products(api, by_brand=brand["id"])
    assert body["data"]
    assert {p["brand"]["id"] for p in body["data"]} == {brand["id"]}


@pytest.mark.api
def test_product_details_match_the_list(api):
    """List and detail must agree. The environment is shared, so if somebody edits the product
    between the two calls we read the list once more before declaring a mismatch."""
    for _ in range(2):
        listed = products(api, page=1)["data"][0]
        detail = api.get(f"/products/{listed['id']}", token=None)
        assert detail.status_code == 200
        body = detail.json()
        if (body["name"], body["price"]) == (listed["name"], listed["price"]):
            return
    pytest.fail(f"list says {listed['name']!r} {listed['price']}, detail says {body['name']!r} {body['price']}")


@pytest.mark.api
def test_unknown_product_returns_404(api):
    response = api.get("/products/DOES-NOT-EXIST", token=None)
    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.xfail(
    reason="DATA-QUALITY-01: the shared catalogue contains products with a price of 0 or below",
    strict=False,
)
def test_every_product_has_a_positive_price(api):
    bad = []
    page = 1
    while True:
        body = products(api, page=page)
        bad += [(p["name"], p["price"]) for p in body["data"] if p["price"] <= 0]
        if page >= body["last_page"]:
            break
        page += 1
    assert not bad, f"products with a non-positive price: {bad}"
