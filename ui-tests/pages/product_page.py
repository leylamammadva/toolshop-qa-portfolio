from .base import BasePage


class ProductPage(BasePage):
    def __init__(self, page, product_id: str):
        super().__init__(page)
        self.path = f"/product/{product_id}"

    @property
    def name(self):
        return self.by_test("product-name")

    @property
    def price(self):
        return self.by_test("unit-price")

    def set_quantity(self, quantity: int):
        self.by_test("quantity").fill(str(quantity))

    def add_to_cart(self):
        self.by_test("add-to-cart").click()
