from .base import BasePage


class CheckoutPage(BasePage):
    path = "/checkout"

    @property
    def cart_total(self):
        return self.by_test("cart-total")

    @property
    def rows(self):
        return self.page.locator("tbody tr")

    def step_cart_to_sign_in(self):
        self.by_test("proceed-1").click()

    def step_confirm_address(self):
        self.by_test("proceed-2").click()

    def pay_cash_on_delivery(self):
        self.by_test("payment-method").select_option("cash-on-delivery")
        self.by_test("finish").click()
