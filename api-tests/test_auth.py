"""Registration, login and the current-user endpoint."""

import base64
import json

import pytest

import time

from common.data import new_user_payload


def claims(token: str) -> dict:
    payload = token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))


@pytest.mark.smoke
@pytest.mark.api
def test_registered_customer_can_log_in(api, fresh_user):
    response = api.login(fresh_user["email"], fresh_user["password"])
    assert response.status_code == 200
    assert response.json()["access_token"]


@pytest.mark.api
def test_login_response_describes_the_token(api, fresh_user):
    body = api.login(fresh_user["email"], fresh_user["password"]).json()
    assert body["token_type"] == "bearer"
    assert 0 < body["expires_in"] <= 3600


@pytest.mark.api
def test_token_is_a_short_lived_jwt_for_a_customer(api, user_a):
    data = claims(user_a["token"])
    assert data["exp"] - data["iat"] <= 3600, "access tokens should be short-lived"
    assert data["role"] == "user"


@pytest.mark.api
def test_wrong_password_is_rejected(api, fresh_user):
    response = api.login(fresh_user["email"], "definitely-not-the-password")
    assert response.status_code == 401
    assert "access_token" not in response.text


@pytest.mark.api
def test_login_does_not_reveal_whether_the_account_exists(api, fresh_user):
    wrong_password = api.login(fresh_user["email"], "definitely-not-the-password")
    unknown_user = api.login("nobody.at.all@example.com", "definitely-not-the-password")
    assert wrong_password.status_code == unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json()


@pytest.mark.api
def test_missing_credentials_are_rejected(api):
    response = api.post("/users/login", json={}, token=None)
    assert response.status_code in (401, 422)


@pytest.mark.api
def test_me_requires_authentication(api):
    assert api.get("/users/me", token=None).status_code == 401


@pytest.mark.api
def test_me_returns_the_logged_in_user(api, user_a):
    response = api.get("/users/me", token=user_a["token"])
    assert response.status_code == 200
    assert response.json()["email"] == user_a["email"]


@pytest.mark.api
def test_me_does_not_expose_password_data(api, user_a):
    fields = api.get("/users/me", token=user_a["token"]).json().keys()
    assert not [f for f in fields if "password" in f.lower() or "hash" in f.lower()]


@pytest.mark.api
def test_garbage_token_is_rejected(api):
    assert api.get("/users/me", token="abc.def.ghi").status_code == 401


@pytest.mark.api
def test_registration_returns_the_new_user_without_the_password(api):
    payload = new_user_payload("qa.reg")
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == payload["email"] and body["id"]
    assert "password" not in body


@pytest.mark.api
def test_duplicate_email_is_rejected(api, user_a):
    payload = {**new_user_payload("qa.dup"), "email": user_a["email"]}
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code == 409
    assert "already exists" in json.dumps(response.json()["email"])


@pytest.mark.api
@pytest.mark.parametrize("password,expected_fragment", [
    ("abc", "at least 8 characters"),
    ("alllowercase1!", "uppercase and one lowercase"),
    ("NoDigitsHere!!", "at least one number"),
    ("NoSymbols1234", "at least one symbol"),
])
def test_password_policy_is_enforced(api, password, expected_fragment):
    payload = {**new_user_payload("qa.pw"), "password": password}
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code == 422
    assert expected_fragment in json.dumps(response.json()["password"])


@pytest.mark.api
def test_password_found_in_a_data_leak_is_rejected(api):
    payload = {**new_user_payload("qa.leak"), "password": "Str0ng!Passw0rd#1"}
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code == 422
    assert "data leak" in json.dumps(response.json()["password"])


@pytest.mark.api
@pytest.mark.parametrize("field", ["first_name", "last_name", "email", "password"])
def test_required_registration_fields(api, field):
    payload = new_user_payload("qa.req")
    del payload[field]
    response = api.post("/users/register", json=payload, token=None)
    assert response.status_code == 422
    assert field in response.json()


@pytest.mark.api
@pytest.mark.xfail(
    reason="BUG-001: registration accepts an e-mail address without '@' and creates the account",
    strict=False,
)
@pytest.mark.parametrize("malformed", ["no-at-sign-{stamp}", "double@@sign-{stamp}"])
def test_malformed_email_addresses_are_rejected(api, malformed):
    payload = {**new_user_payload("qa.mail"), "email": malformed.format(stamp=int(time.time()))}
    assert api.post("/users/register", json=payload, token=None).status_code in (409, 422)


@pytest.mark.api
def test_logout_succeeds_for_a_logged_in_user(api):
    payload = new_user_payload("qa.out")
    api.post("/users/register", json=payload, token=None)
    token = api.login(payload["email"], payload["password"]).json()["access_token"]
    assert api.get("/users/logout", token=token).status_code == 200
