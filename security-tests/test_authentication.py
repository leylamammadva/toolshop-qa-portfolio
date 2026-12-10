"""Authentication and session handling."""

import base64
import json

import pytest

from common.data import new_user_payload


def _b64(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def _claims(token: str) -> dict:
    payload = token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))


@pytest.mark.security
def test_token_with_a_modified_payload_is_rejected(api, user_a):
    """Changing a claim must invalidate the signature."""
    header, payload, signature = user_a["token"].split(".")
    claims = _claims(user_a["token"])
    claims["role"] = "admin"
    forged = f"{header}.{_b64(claims)}.{signature}"
    assert api.get("/users", token=forged).status_code in (401, 403)


@pytest.mark.security
def test_unsigned_token_is_rejected(api, user_a):
    """The 'alg: none' attack: a token that claims to need no signature."""
    claims = _claims(user_a["token"])
    forged = f"{_b64({'typ': 'JWT', 'alg': 'none'})}.{_b64(claims)}."
    assert api.get("/users/me", token=forged).status_code == 401


@pytest.mark.security
def test_registration_ignores_attempts_to_choose_a_role(api):
    """Mass assignment: extra fields in the request must not change the role."""
    payload = {**new_user_payload("qa.mass"), "role": "admin", "is_admin": True}
    created = api.post("/users/register", json=payload, token=None)
    assert created.status_code in (201, 422)
    if created.status_code == 201:
        token = api.login(payload["email"], payload["password"]).json()["access_token"]
        assert _claims(token)["role"] == "user"
        assert api.get("/users", token=token).status_code == 403


@pytest.mark.security
def test_logout_invalidates_the_token(api):
    payload = new_user_payload("qa.logout")
    api.post("/users/register", json=payload, token=None)
    token = api.login(payload["email"], payload["password"]).json()["access_token"]
    assert api.get("/users/me", token=token).status_code == 200
    api.get("/users/logout", token=token)
    assert api.get("/users/me", token=token).status_code == 401


@pytest.mark.security
def test_changing_the_password_requires_the_current_password(api, fresh_user):
    new = "N3w!" + fresh_user["password"][:12]
    response = api.post("/users/change-password", token=fresh_user["token"], json={
        "current_password": "not-my-password", "new_password": new, "new_password_confirmation": new})
    assert response.status_code in (400, 401, 403, 422)


@pytest.mark.security
@pytest.mark.xfail(
    reason="BUG-004: forgot-password answers differently for known and unknown e-mail addresses",
    strict=False,
)
def test_forgot_password_does_not_reveal_which_accounts_exist(api, fresh_user):
    known = api.post("/users/forgot-password", json={"email": fresh_user["email"]}, token=None)
    unknown = api.post("/users/forgot-password", json={"email": "nobody.at.all.zz@example.com"}, token=None)
    assert known.status_code == unknown.status_code
