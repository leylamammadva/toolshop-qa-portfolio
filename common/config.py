"""Environment configuration.

The suites target the current ("stable") deployment of the Toolshop practice application.
URLs can be overridden with TOOLSHOP_UI_URL and TOOLSHOP_API_URL, for example to point the
suite at a self-hosted copy of the application.

Note: the separate "with-bugs" deployment is an OLDER version of the application (numeric ids,
no /carts endpoint, a different registration format), so these suites do not run against it.
"""

import os

UI_URL = os.environ.get("TOOLSHOP_UI_URL", "https://practicesoftwaretesting.com")
API_URL = os.environ.get("TOOLSHOP_API_URL", "https://api.practicesoftwaretesting.com")
ENV_NAME = "custom" if ("TOOLSHOP_UI_URL" in os.environ or "TOOLSHOP_API_URL" in os.environ) else "stable"

REQUEST_TIMEOUT = float(os.environ.get("TOOLSHOP_TIMEOUT", "20"))
