"""Test data. Everything is synthetic; no real personal data is used."""

from __future__ import annotations

import secrets
import time


def strong_password() -> str:
    """A random password that satisfies the policy and is not in a known data leak."""
    return secrets.token_urlsafe(10) + "aA1!"


def new_user_payload(prefix: str = "qa") -> dict:
    stamp = f"{int(time.time())}{secrets.token_hex(2)}"
    return {
        "first_name": "QA",
        "last_name": "Tester",
        "address": {
            "street": "Test Street 1",
            "city": "Testville",
            "state": "TS",
            "country": "NL",
            "postal_code": "1234AB",
        },
        "phone": "0612345678",
        "dob": "1990-01-01",
        "email": f"{prefix}.{stamp}@example.com",
        "password": strong_password(),
    }
