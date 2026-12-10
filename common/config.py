"""Environment configuration.

TOOLSHOP_ENV selects which deployment the suite runs against:

    stable  (default)  https://practicesoftwaretesting.com
    bugs               https://with-bugs.practicesoftwaretesting.com (seeded defects)

Running the same tests against both is how the suite shows that it can detect defects.
"""

import os

ENVIRONMENTS = {
    "stable": {
        "ui": "https://practicesoftwaretesting.com",
        "api": "https://api.practicesoftwaretesting.com",
    },
    "bugs": {
        "ui": "https://with-bugs.practicesoftwaretesting.com",
        "api": "https://api-with-bugs.practicesoftwaretesting.com",
    },
}

ENV_NAME = os.environ.get("TOOLSHOP_ENV", "stable").lower()
if ENV_NAME not in ENVIRONMENTS:
    raise SystemExit(f"TOOLSHOP_ENV must be one of {sorted(ENVIRONMENTS)}, got '{ENV_NAME}'")

UI_URL = os.environ.get("TOOLSHOP_UI_URL", ENVIRONMENTS[ENV_NAME]["ui"])
API_URL = os.environ.get("TOOLSHOP_API_URL", ENVIRONMENTS[ENV_NAME]["api"])

# Public demo account documented by the application.
DEMO_CUSTOMER_EMAIL = "customer@practicesoftwaretesting.com"
DEMO_CUSTOMER_PASSWORD = "welcome01"

REQUEST_TIMEOUT = float(os.environ.get("TOOLSHOP_TIMEOUT", "20"))
