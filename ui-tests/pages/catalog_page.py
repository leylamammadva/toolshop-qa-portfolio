from .base import BasePage


class CatalogPage(BasePage):
    path = "/"

    @property
    def product_names(self):
        return self.by_test("product-name")

    @property
    def product_prices(self):
        return self.by_test("product-price")

    def search(self, term: str):
        self.by_test("search-query").fill(term)
        self.by_test("search-submit").click()

    def sort_by(self, label: str):
        self.by_test("sort").select_option(label=label)

    def prices(self) -> list[float]:
        return [float(t.replace("$", "").replace(",", "")) for t in self.product_prices.all_inner_texts()]
