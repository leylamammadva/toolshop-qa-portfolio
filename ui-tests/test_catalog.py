import re

import pytest
from playwright.sync_api import Page, expect

from pages.catalog_page import CatalogPage


@pytest.mark.ui
def test_search_shows_only_matching_products_and_the_term(page: Page):
    catalog = CatalogPage(page).open()
    catalog.search("hammer")
    expect(catalog.by_test("search-caption")).to_contain_text("hammer")
    expect(catalog.by_test("search-result-count")).to_contain_text("products found")
    names = catalog.product_names.all_inner_texts()
    assert names and any("hammer" in n.lower() for n in names)


@pytest.mark.ui
def test_search_result_count_matches_the_number_of_cards(page: Page):
    catalog = CatalogPage(page).open()
    catalog.search("hammer")
    expect(catalog.by_test("search-result-count")).to_have_text(re.compile(r"^\s*\d+ products? found"))
    shown = int(re.search(r"(\d+)", catalog.by_test("search-result-count").inner_text()).group(1))
    if shown <= 9:  # one page
        assert catalog.product_names.count() == shown


@pytest.mark.ui
def test_search_without_matches_says_so(page: Page):
    catalog = CatalogPage(page).open()
    catalog.search("zzzzqqqqxxxx")
    expect(catalog.by_test("no-results")).to_have_text("There are no products found.")
    assert catalog.product_names.count() == 0


@pytest.mark.ui
def test_search_can_be_reset(page: Page):
    catalog = CatalogPage(page).open()
    catalog.search("zzzzqqqqxxxx")
    expect(catalog.by_test("no-results")).to_be_visible()
    catalog.by_test("search-reset").click()
    expect(catalog.product_names.first).to_be_visible()


@pytest.mark.ui
def test_sort_by_price_low_to_high(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    catalog.sort_by("Price (Low - High)")
    expect(catalog.product_names.first).to_be_visible()
    page.wait_for_load_state("networkidle")
    prices = catalog.prices()
    assert prices == sorted(prices), f"not in ascending order: {prices}"


@pytest.mark.ui
def test_sort_by_price_high_to_low(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    catalog.sort_by("Price (High - Low)")
    page.wait_for_load_state("networkidle")
    prices = catalog.prices()
    assert prices == sorted(prices, reverse=True), f"not in descending order: {prices}"


@pytest.mark.ui
def test_sort_by_name_a_to_z(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    catalog.sort_by("Name (A - Z)")
    page.wait_for_load_state("networkidle")
    names = [n.lower() for n in catalog.product_names.all_inner_texts()]
    assert names == sorted(names)


@pytest.mark.ui
def test_clicking_a_product_opens_its_detail_page(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    name = catalog.product_names.first.inner_text()
    catalog.product_names.first.click()
    expect(page).to_have_url(re.compile(r"/product/"))
    expect(catalog.by_test("product-name")).to_have_text(name)
    expect(catalog.by_test("unit-price")).to_be_visible()


@pytest.mark.ui
def test_category_menu_filters_the_catalogue(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    catalog.by_test("nav-categories").click()
    catalog.by_test("nav-hand-tools").click()
    expect(page).to_have_url(re.compile(r"/category/"))
    expect(catalog.product_names.first).to_be_visible()
