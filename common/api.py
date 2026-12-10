"""A small API client. Tests call it instead of using `requests` directly so that
base URL, timeout and authentication live in one place."""

from __future__ import annotations

import time

import requests

from . import config

MAX_RATE_LIMIT_WAITS = 2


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
        attempts = 2 if method.upper() == "GET" else 1  # only safe, repeatable requests are retried
        for attempt in range(attempts):
            try:
                return self._send(method, path, merged, **kwargs)
            except (requests.ConnectionError, requests.Timeout):
                if attempt == attempts - 1:
                    raise
                time.sleep(1)

    def _send(self, method: str, path: str, headers: dict, **kwargs) -> requests.Response:
        """Send once. The API allows about 60 requests a minute; on HTTP 429 the request was
        not processed, so waiting for the time the server names and sending it again is safe."""
        for _ in range(MAX_RATE_LIMIT_WAITS + 1):
            response = self.session.request(method, f"{self.base}{path}", headers=headers,
                                            timeout=config.REQUEST_TIMEOUT, **kwargs)
            if response.status_code != 429:
                return response
            wait = min(int(response.headers.get("Retry-After", 20)), 65)
            time.sleep(wait)
        return response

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
