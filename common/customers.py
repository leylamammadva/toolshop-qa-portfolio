"""A registered customer whose access token renews itself.

Tokens live for about five minutes, but a full run of the suites takes longer, so a token that
was valid at the start would be rejected later. `Customer.token` signs in again when the token
is older than `MAX_AGE` seconds."""

from __future__ import annotations

import time

from .api import Api

MAX_AGE = 180  # seconds; well below the five-minute lifetime


class Customer:
    def __init__(self, api: Api, user_id: str, payload: dict):
        self._api = api
        self.id = user_id
        self.payload = payload
        self.email = payload["email"]
        self.password = payload["password"]
        self._token = ""
        self._issued = 0.0

    @property
    def token(self) -> str:
        if not self._token or time.monotonic() - self._issued > MAX_AGE:
            response = self._api.login(self.email, self.password)
            assert response.status_code == 200, f"sign-in failed: {response.status_code} {response.text}"
            self._token = response.json()["access_token"]
            self._issued = time.monotonic()
        return self._token

    # Tests read customers like dictionaries: user["token"], user["id"], ...
    def __getitem__(self, key: str):
        return getattr(self, key)
