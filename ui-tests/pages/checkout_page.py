import re

from playwright.sync_api import expect

from .base import BasePage


class CheckoutPage(BasePage):
    """The checkout is one page with four steps: cart, sign-in, billing address, payment."""

    path = "/checkout"

    @property
    def cart_total(self):
        return self.by_test("cart-total")

    @property
    def rows(self):
        return self.page.locator("tbody tr")

    def proceed_from_cart(self):
        self.by_test("proceed-1").click()

    def proceed_from_sign_in(self):
        self.by_test("proceed-2").click()

    def proceed_from_address(self):
        expect(self.by_test("street")).to_have_value(re.compile(r".+"))
        self.by_test("proceed-3").click()

    def pay_cash_on_delivery(self):
        """Payment has two clicks: the first checks the payment, the second places the order."""
        self.by_test("payment-method").select_option("cash-on-delivery")
        self.by_test("finish").click()
        expect(self.page.get_by_text("Payment was successful")).to_be_visible()
        self.by_test("finish").click()
