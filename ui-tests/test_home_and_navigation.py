import re

import pytest
from playwright.sync_api import Page, expect

from pages.catalog_page import CatalogPage


@pytest.mark.smoke
@pytest.mark.ui
def test_home_page_shows_the_product_grid(page: Page):
    catalog = CatalogPage(page).open()
    expect(page).to_have_title(re.compile("Toolshop"))
    expect(catalog.product_names.first).to_be_visible()
    assert catalog.product_names.count() == 9


@pytest.mark.ui
def test_every_product_card_shows_a_price(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_prices.first).to_be_visible()
    assert catalog.product_prices.count() == catalog.product_names.count()
    assert all(price > 0 for price in catalog.prices())


@pytest.mark.ui
def test_main_navigation_is_present(page: Page):
    CatalogPage(page).open()
    for name in ("nav-home", "nav-categories", "nav-contact", "nav-sign-in"):
        expect(page.locator(f"[data-test='{name}']")).to_be_visible()


@pytest.mark.ui
def test_pagination_moves_to_a_different_set_of_products(page: Page):
    catalog = CatalogPage(page).open()
    expect(catalog.product_names.first).to_be_visible()
    first_page = catalog.product_names.all_inner_texts()
    page.locator("[data-test='pagination-next']").click()
    expect(catalog.product_names.first).not_to_have_text(first_page[0])
    assert catalog.product_names.all_inner_texts() != first_page
