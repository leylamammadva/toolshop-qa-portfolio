"""Brands and categories: read-only checks. Write endpoints are covered in security-tests."""

import pytest


@pytest.mark.smoke
@pytest.mark.api
def test_brands_list_is_not_empty(api):
    response = api.get("/brands", token=None)
    assert response.status_code == 200
    brands = response.json()
    assert brands and all({"id", "name", "slug"} <= set(b) for b in brands)


@pytest.mark.api
def test_brand_ids_are_unique(api):
    ids = [b["id"] for b in api.get("/brands", token=None).json()]
    assert len(ids) == len(set(ids))


@pytest.mark.api
def test_brand_can_be_fetched_by_id(api):
    brand = api.get("/brands", token=None).json()[0]
    response = api.get(f"/brands/{brand['id']}", token=None)
    assert response.status_code == 200
    assert response.json()["id"] == brand["id"]


@pytest.mark.api
def test_unknown_brand_returns_404(api):
    assert api.get("/brands/DOES-NOT-EXIST", token=None).status_code == 404


@pytest.mark.api
def test_brand_search_finds_a_known_brand(api):
    response = api.get("/brands/search", params={"q": "Forge"}, token=None)
    assert response.status_code == 200
    assert any("forge" in b["name"].lower() for b in response.json())


@pytest.mark.smoke
@pytest.mark.api
def test_category_tree_has_the_expected_shape(api):
    response = api.get("/categories/tree", token=None)
    assert response.status_code == 200
    tree = response.json()
    assert tree
    for node in tree:
        assert {"id", "name", "slug", "sub_categories"} <= set(node)
        assert node["parent_id"] is None, "top-level categories must have no parent"
        for child in node["sub_categories"]:
            assert child["parent_id"] == node["id"]


@pytest.mark.api
def test_category_slugs_are_unique_among_top_level_categories(api):
    slugs = [n["slug"] for n in api.get("/categories/tree", token=None).json()]
    assert len(slugs) == len(set(slugs))


@pytest.mark.api
def test_filtering_by_a_sub_category_returns_only_its_products(api):
    """Products belong to leaf categories. Other testers add empty categories, so use the first
    sub-category that has products."""
    for parent in api.get("/categories/tree", token=None).json():
        for child in parent["sub_categories"]:
            response = api.get("/products", params={"by_category": child["id"]}, token=None)
            assert response.status_code == 200
            body = response.json()
            if body["total"] > 0:
                assert {p["category"]["id"] for p in body["data"]} == {child["id"]}
                return
    pytest.fail("no sub-category has any product")
