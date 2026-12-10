from playwright.sync_api import Page

from common import config


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(config.UI_URL + self.path)
        return self

    def by_test(self, name: str):
        """Locate by the application's own data-test attribute: stable and meaningful."""
        return self.page.locator(f"[data-test='{name}']")

    @property
    def signed_in_name(self):
        return self.by_test("nav-menu")

    def sign_out(self):
        self.by_test("nav-menu").click()
        self.by_test("nav-sign-out").click()
