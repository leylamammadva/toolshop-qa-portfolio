import re

import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.ui
def test_customer_can_sign_in_and_sees_their_name(page: Page, ui_user):
    login = LoginPage(page).open()
    login.sign_in(ui_user["email"], ui_user["password"])
    expect(page).to_have_url(re.compile(r"/account$"))
    expect(login.signed_in_name).to_contain_text("QA Tester")


@pytest.mark.ui
def test_wrong_password_shows_an_error_and_stays_on_the_login_page(page: Page, ui_user):
    login = LoginPage(page).open()
    login.sign_in(ui_user["email"], "Wrong-pass-1A!")
    expect(login.error).to_have_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login"))


@pytest.mark.ui
def test_empty_form_shows_required_field_messages(page: Page):
    login = LoginPage(page).open()
    login.by_test("login-submit").click()
    expect(login.by_test("email-error")).to_have_text("Email is required")
    expect(login.by_test("password-error")).to_be_visible()


@pytest.mark.ui
def test_error_message_does_not_reveal_whether_the_email_exists(page: Page, ui_user):
    login = LoginPage(page).open()
    login.sign_in("nobody.at.all@example.com", "Wrong-pass-1A!")
    expect(login.error).to_have_text("Invalid email or password")


@pytest.mark.ui
def test_customer_can_sign_out(signed_in_page: Page):
    page = signed_in_page
    page.goto("/account")
    expect(LoginPage(page).signed_in_name).to_contain_text("QA Tester")
    LoginPage(page).sign_out()
    expect(page.locator("[data-test='nav-sign-in']")).to_be_visible()


@pytest.mark.security
@pytest.mark.ui
def test_account_page_is_not_available_when_signed_out(page: Page):
    page.goto("/account")
    expect(page).to_have_url(re.compile(r"/auth/login"))
