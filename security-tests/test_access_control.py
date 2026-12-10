"""Access control: who may read or change what.

Rules used here (OWASP API Security Top 10 2023: API1 BOLA, API2 Broken Authentication,
API5 Broken Function Level Authorization):
  * anonymous users reach no personal or administrative data;
  * a customer reaches only their own data;
  * only administrators change the catalogue.

All write checks send an EMPTY payload. A secure API answers 401/403 before it validates the
payload; an API that answers 422 (validation error) has already let the caller in. Nothing is
created, changed or deleted in the shared environment.
"""

import pytest

PROTECTED_READS = ["/users", "/users/me", "/invoices", "/favorites", "/reports/total-sales-of-years",
                   "/reports/top10-purchased-products"]


@pytest.mark.security
@pytest.mark.parametrize("path", PROTECTED_READS)
def test_anonymous_users_cannot_read_protected_data(api, path):
    assert api.get(path, token=None).status_code == 401


@pytest.mark.security
@pytest.mark.parametrize("path", ["/users", "/reports/total-sales-of-years", "/reports/customers-by-country"])
def test_customers_cannot_use_administrator_reads(api, user_a, path):
    assert api.get(path, token=user_a["token"]).status_code == 403


@pytest.mark.security
def test_customer_cannot_read_another_customers_profile(api, user_a, user_b):
    response = api.get(f"/users/{user_a['id']}", token=user_b["token"])
    assert response.status_code in (403, 404)
    assert user_a["email"] not in response.text


@pytest.mark.security
def test_customer_can_read_their_own_profile(api, user_a):
    response = api.get(f"/users/{user_a['id']}", token=user_a["token"])
    assert response.status_code == 200
    assert response.json()["email"] == user_a["email"]


@pytest.mark.security
def test_customer_cannot_read_another_customers_invoice(api, user_a_invoice, user_b):
    """BOLA / IDOR: the invoice id is the only thing protecting the data."""
    response = api.get(f"/invoices/{user_a_invoice['id']}", token=user_b["token"])
    assert response.status_code in (403, 404)
    assert user_a_invoice["invoice_number"] not in response.text


@pytest.mark.security
def test_invoice_list_contains_only_the_callers_invoices(api, user_a, user_b, user_a_invoice):
    mine = api.get("/invoices", token=user_a["token"]).json()["data"]
    theirs = api.get("/invoices", token=user_b["token"]).json()["data"]
    assert {i["id"] for i in mine}.isdisjoint({i["id"] for i in theirs})
    assert all(i["user_id"] == user_a["id"] for i in mine)


@pytest.mark.security
@pytest.mark.xfail(
    reason="BUG-003: a customer account reaches the catalogue write endpoints (validation runs before any role check)",
    strict=False,
)
@pytest.mark.parametrize("path", ["/brands", "/categories", "/products"])
def test_customers_cannot_create_catalogue_entries(api, user_a, path):
    assert api.post(path, json={}, token=user_a["token"]).status_code in (401, 403)


@pytest.mark.security
@pytest.mark.xfail(
    reason="BUG-003: catalogue write endpoints are reachable without authentication (validation runs first)",
    strict=False,
)
@pytest.mark.parametrize("path", ["/brands", "/categories", "/products"])
def test_anonymous_users_cannot_reach_catalogue_write_endpoints(api, path):
    response = api.post(path, json={}, token=None)
    assert response.status_code in (401, 403), (
        f"POST {path} without a token answered {response.status_code}: the request got as far as validation"
    )
