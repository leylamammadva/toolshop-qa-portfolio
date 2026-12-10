"""Shared fixtures for the API and security suites."""

from __future__ import annotations

import pytest

from common import config
from common.api import Api
from common.data import new_user_payload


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


@pytest.fixture(scope="session")
def demo_token(api) -> str:
    response = api.login(config.DEMO_CUSTOMER_EMAIL, config.DEMO_CUSTOMER_PASSWORD)
    assert response.status_code == 200, f"demo account login failed: {response.status_code}"
    return response.json()["access_token"]


def _register_and_login(api: Api, prefix: str) -> dict:
    payload = new_user_payload(prefix)
    created = api.post("/users/register", json=payload, token=None)
    assert created.status_code == 201, created.text
    login = api.login(payload["email"], payload["password"])
    assert login.status_code == 200, login.text
    return {
        "id": created.json()["id"],
        "email": payload["email"],
        "password": payload["password"],
        "token": login.json()["access_token"],
        "payload": payload,
    }


@pytest.fixture(scope="session")
def user_a(api) -> dict:
    """A freshly registered customer. Tokens last about five minutes."""
    return _register_and_login(api, "qa.a")


@pytest.fixture(scope="session")
def user_b(api) -> dict:
    """A second customer, used to check that users cannot reach each other's data."""
    return _register_and_login(api, "qa.b")
