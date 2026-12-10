"""A small API client. Tests call it instead of using `requests` directly so that
base URL, timeout and authentication live in one place."""

from __future__ import annotations

import requests

from . import config


class Api:
    def __init__(self, token: str | None = None):
        self.base = config.API_URL.rstrip("/")
        self.session = requests.Session()
        self.token = token

    def _headers(self, extra: dict | None = None) -> dict:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if extra:
            headers.update(extra)
        return headers

    def request(self, method: str, path: str, *, token: str | None = "__default__",
                headers: dict | None = None, **kwargs) -> requests.Response:
        """Send a request. Pass token=None to send it without authentication."""
        merged = self._headers(headers)
        if token is None:
            merged.pop("Authorization", None)
        elif token != "__default__":
            merged["Authorization"] = f"Bearer {token}"
        return self.session.request(
            method, f"{self.base}{path}", headers=merged,
            timeout=config.REQUEST_TIMEOUT, **kwargs,
        )

    def get(self, path, **kw):
        return self.request("GET", path, **kw)

    def post(self, path, **kw):
        return self.request("POST", path, **kw)

    def put(self, path, **kw):
        return self.request("PUT", path, **kw)

    def delete(self, path, **kw):
        return self.request("DELETE", path, **kw)

    def login(self, email: str, password: str) -> requests.Response:
        return self.post("/users/login", json={"email": email, "password": password}, token=None)
