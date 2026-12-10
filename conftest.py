"""Shared fixtures for the API and security suites."""

from __future__ import annotations

import pytest

from common import config
from common.api import Api
from common.customers import Customer
from common.data import new_user_payload
from common.shop import place_order


def pytest_report_header(config_obj=None, *args, **kwargs):  # pragma: no cover
    return f"Toolshop environment: {config.ENV_NAME} ({config.API_URL})"


def pytest_collection_modifyitems(config, items):
    """Tests marked 'destructive' write to a shared environment, so they only run on request."""
    if config.getoption("-m"):
        return
    skip = pytest.mark.skip(reason="destructive test: run with -m destructive")
    for item in items:
        if "destructive" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def api() -> Api:
    return Api()


def _register_and_login(api: Api, prefix: str) -> Customer:
    payload = new_user_payload(prefix)
    created = api.post("/users/register", json=payload, token=None)
    assert created.status_code == 201, created.text
    customer = Customer(api, created.json()["id"], payload)
    assert customer.token  # sign in once now so that a broken account fails here, not later
    return customer


@pytest.fixture(scope="session")
def user_a(api) -> Customer:
    """A freshly registered customer. Tokens last about five minutes."""
    return _register_and_login(api, "qa.a")


@pytest.fixture(scope="session")
def user_b(api) -> Customer:
    """A second customer, used to check that users cannot reach each other's data."""
    return _register_and_login(api, "qa.b")


@pytest.fixture
def fresh_user(api) -> Customer:
    """A brand-new customer for one test. Use it for anything that can lock an account
    (wrong passwords) so that the shared session users stay usable."""
    return _register_and_login(api, "qa.fresh")


@pytest.fixture(scope="session")
def user_a_invoice(api, user_a) -> dict:
    """One real order by user A, for tests that need somebody else's data to try to reach."""
    return place_order(api, user_a)
