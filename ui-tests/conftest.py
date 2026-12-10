"""Browser fixtures. The suite creates its users through the API (fast and reliable) and
uses the browser only for what is being tested."""

from __future__ import annotations

import pytest

from common import config
from common.api import Api
from common.data import new_user_payload
from common.shop import billing_address


@pytest.fixture(scope="session")
def base_url():
    return config.UI_URL


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1280, "height": 900}, "locale": "en-US"}


def _valid_address_payload(api: Api, prefix: str) -> dict:
    """A user whose profile address is accepted by checkout (the application checks it)."""
    address = billing_address(api)
    payload = new_user_payload(prefix)
    street, house_number = address["billing_street"].rsplit(" ", 1)  # the form has a separate house-number field
    payload["address"] = {
        "street": street, "house_number": house_number, "city": address["billing_city"],
        "state": address["billing_state"], "country": address["billing_country"],
        "postal_code": address["billing_postal_code"],
    }
    return payload


@pytest.fixture
def ui_user():
    """A registered customer, created through the API for this one test."""
    api = Api()
    payload = _valid_address_payload(api, "qa.ui")
    created = api.post("/users/register", json=payload, token=None)
    assert created.status_code == 201, created.text
    return {"id": created.json()["id"], "email": payload["email"], "password": payload["password"],
            "payload": payload}


@pytest.fixture
def signed_in_page(page, ui_user):
    """A page that is already signed in (the token is placed where the application keeps it)."""
    api = Api()
    token = api.login(ui_user["email"], ui_user["password"]).json()["access_token"]
    # Seed the token once per tab. Without the flag it would be written again after sign-out.
    page.add_init_script(
        "if (!sessionStorage.getItem('qa-seeded')) {"
        f"  localStorage.setItem('auth-token', '{token}'); sessionStorage.setItem('qa-seeded', '1'); }}"
    )
    page.ui_user = ui_user
    return page
