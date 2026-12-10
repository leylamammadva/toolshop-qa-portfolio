"""Browser-side security checks: cross-site scripting (XSS) and handling of secrets.

The payloads only set a flag on `window`; they cannot do anything else."""

import pytest
from playwright.sync_api import Page, expect

from common.api import Api
from common.data import new_user_payload
from pages.catalog_page import CatalogPage
from pages.login_page import LoginPage

XSS = '"><img src=x onerror="window.__xss=1">'


def xss_ran(page: Page) -> bool:
    return bool(page.evaluate("() => window.__xss === 1"))


@pytest.mark.security
@pytest.mark.ui
def test_search_text_is_not_executed_as_markup(page: Page):
    catalog = CatalogPage(page).open()
    catalog.search(XSS)
    expect(catalog.by_test("search-caption")).to_be_visible()
    page.wait_for_timeout(500)
    assert not xss_ran(page), "the search term was rendered as HTML and its script ran"
    assert "img src=x" in catalog.by_test("search-caption").inner_text(), "the term should be shown as plain text"


@pytest.mark.security
@pytest.mark.ui
def test_stored_profile_name_is_not_executed_as_markup(page: Page):
    """Stored XSS: the name is saved by registration and shown on later pages."""
    api = Api()
    payload = {**new_user_payload("qa.xss"), "first_name": XSS}
    assert api.post("/users/register", json=payload, token=None).status_code == 201
    LoginPage(page).open().sign_in(payload["email"], payload["password"])
    expect(LoginPage(page).signed_in_name).to_be_visible()
    page.goto("/profile")
    page.wait_for_load_state("networkidle")
    assert not xss_ran(page), "the stored name was rendered as HTML and its script ran"


@pytest.mark.security
@pytest.mark.ui
def test_password_field_masks_input(page: Page):
    login = LoginPage(page).open()
    assert login.by_test("password").get_attribute("type") == "password"


@pytest.mark.security
@pytest.mark.ui
@pytest.mark.xfail(
    reason="OBS-001: the access token is kept in localStorage, where any script running on the page can read it",
    strict=False,
)
def test_access_token_is_not_readable_by_page_scripts(signed_in_page: Page):
    page = signed_in_page
    page.goto("/account")
    expect(LoginPage(page).signed_in_name).to_be_visible()
    keys = page.evaluate("() => Object.keys(localStorage).concat(Object.keys(sessionStorage))")
    assert "auth-token" not in keys, "a bearer token is stored in web storage"
