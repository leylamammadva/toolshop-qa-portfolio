"""Input handling and error disclosure. Payloads are the harmless textbook ones: the goal is to
see that the API stays calm (no 5xx, no stack trace, no echo of dangerous markup), not to exploit anything."""

import pytest

SEARCH_PAYLOADS = [
    "' OR '1'='1",
    "1; DROP TABLE products;--",
    "<script>alert(1)</script>",
    "%00",
    "A" * 2000,
]
LEAK_MARKERS = ["stack trace", "vendor/", "sqlstate", "syntax error", "illuminate\\", "pdoexception", ".php"]


@pytest.mark.security
@pytest.mark.parametrize("payload", SEARCH_PAYLOADS, ids=["sqli-quote", "sqli-drop", "xss-script", "null-byte", "long"])
def test_search_handles_hostile_input_without_server_errors(api, payload):
    response = api.get("/products/search", params={"q": payload}, token=None)
    assert response.status_code < 500, f"server error for payload {payload[:30]!r}"
    body = response.text.lower()
    assert not [m for m in LEAK_MARKERS if m in body]


@pytest.mark.security
def test_search_does_not_return_every_product_for_a_boolean_injection(api):
    everything = api.get("/products", token=None).json()["total"]
    result = api.get("/products/search", params={"q": "' OR '1'='1"}, token=None).json()
    assert result["total"] < everything, "the boolean payload behaved like 'match everything'"


@pytest.mark.security
def test_malformed_json_gets_a_client_error_without_internals(api):
    response = api.post("/users/login", data="{this is not json", token=None,
                        headers={"Content-Type": "application/json"})
    assert 400 <= response.status_code < 500
    assert not [m for m in LEAK_MARKERS if m in response.text.lower()]


@pytest.mark.security
def test_unknown_route_does_not_leak_internals(api):
    response = api.get("/this/route/does/not/exist", token=None)
    assert response.status_code == 404
    assert not [m for m in LEAK_MARKERS if m in response.text.lower()]


@pytest.mark.security
def test_oversized_name_is_rejected_cleanly(api):
    from common.data import new_user_payload
    payload = {**new_user_payload("qa.big"), "first_name": "A" * 5000}
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code in (413, 422), f"answered {response.status_code} for a 5000-character name"
