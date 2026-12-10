import re

import pytest
from playwright.sync_api import Page, expect

from common.api import Api
from pages.catalog_page import CatalogPage
from pages.checkout_page import CheckoutPage
from pages.product_page import ProductPage


def first_product():
    return Api().get("/products", token=None).json()["data"][0]


def add_to_cart(page: Page, product: dict, quantity: int = 1) -> ProductPage:
    product_page = ProductPage(page, product["id"]).open()
    expect(product_page.name).to_have_text(product["name"])
    if quantity != 1:
        product_page.set_quantity(quantity)
    product_page.add_to_cart()
    expect(page.locator("[data-test='nav-cart']")).to_be_visible()
    return product_page


@pytest.mark.ui
def test_product_page_shows_the_catalogue_price(page: Page):
    product = first_product()
    product_page = ProductPage(page, product["id"]).open()
    expect(product_page.price).to_have_text(f"{product['price']:.2f}")


@pytest.mark.ui
def test_adding_a_product_shows_the_cart_with_one_item(page: Page):
    add_to_cart(page, first_product())
    expect(page.locator("[data-test='cart-quantity']")).to_have_text("1")


@pytest.mark.ui
def test_cart_page_lists_the_product_and_its_total(page: Page):
    product = first_product()
    add_to_cart(page, product, quantity=2)
    checkout = CheckoutPage(page).open()
    expect(checkout.rows).to_have_count(1)
    expect(checkout.by_test("product-title")).to_contain_text(product["name"])
    expected = f"${product['price'] * 2:,.2f}"
    expect(checkout.cart_total).to_have_text(expected)


@pytest.mark.ui
def test_changing_the_quantity_updates_the_total(page: Page):
    product = first_product()
    add_to_cart(page, product)
    checkout = CheckoutPage(page).open()
    expect(checkout.cart_total).to_have_text(f"${product['price']:,.2f}")
    checkout.by_test("product-quantity").fill("3")
    checkout.by_test("product-quantity").press("Tab")
    expect(checkout.cart_total).to_have_text(f"${product['price'] * 3:,.2f}")


@pytest.mark.ui
def test_cart_survives_a_page_reload(page: Page):
    add_to_cart(page, first_product())
    page.reload()
    expect(page.locator("[data-test='cart-quantity']")).to_have_text("1")


@pytest.mark.smoke
@pytest.mark.ui
def test_customer_can_complete_a_purchase_with_cash_on_delivery(signed_in_page: Page):
    """The main revenue journey, end to end: product -> cart -> sign-in step -> address -> payment."""
    page = signed_in_page
    product = first_product()
    add_to_cart(page, product, quantity=2)

    checkout = CheckoutPage(page).open()
    expect(checkout.cart_total).to_have_text(f"${product['price'] * 2:,.2f}")
    checkout.proceed_from_cart()
    checkout.proceed_from_sign_in()
    checkout.proceed_from_address()
    checkout.pay_cash_on_delivery()

    expect(page.get_by_text(re.compile("Thanks for your order"))).to_be_visible()

    # The invoice must exist on the server and carry the right amount.
    api = Api()
    token = api.login(page.ui_user["email"], page.ui_user["password"]).json()["access_token"]
    invoices = api.get("/invoices", token=token).json()["data"]
    assert len(invoices) == 1
    assert invoices[0]["invoice_number"] in page.inner_text("body")
    assert invoices[0]["total"] == pytest.approx(product["price"] * 2, abs=0.01)
