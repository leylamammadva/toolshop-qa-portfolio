"""Transport security and response headers (OWASP Secure Headers project)."""

import pytest
import requests

from common import config

API_ENDPOINT = "/products?page=1"


def _headers(url: str) -> dict:
    return {k.lower(): v for k, v in requests.get(url, timeout=config.REQUEST_TIMEOUT).headers.items()}


@pytest.fixture(scope="module")
def api_headers():
    return _headers(config.API_URL + API_ENDPOINT)


@pytest.fixture(scope="module")
def ui_headers():
    return _headers(config.UI_URL + "/")


@pytest.mark.security
def test_api_redirects_plain_http_to_https():
    plain = config.API_URL.replace("https://", "http://") + API_ENDPOINT
    response = requests.get(plain, allow_redirects=False, timeout=config.REQUEST_TIMEOUT)
    assert response.status_code in (301, 302, 307, 308)
    assert response.headers["Location"].startswith("https://")


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-005: the web application answers 200 over plain HTTP instead of redirecting to HTTPS",
                   strict=False)
def test_web_application_redirects_plain_http_to_https():
    plain = config.UI_URL.replace("https://", "http://") + "/"
    response = requests.get(plain, allow_redirects=False, timeout=config.REQUEST_TIMEOUT)
    assert response.status_code in (301, 302, 307, 308), f"plain HTTP answered {response.status_code}"


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-006: security response headers are missing", strict=False)
@pytest.mark.parametrize("header", ["strict-transport-security", "x-content-type-options"])
def test_api_sends_basic_security_headers(api_headers, header):
    assert header in api_headers, f"{header} is missing from the API responses"


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-006: security response headers are missing", strict=False)
@pytest.mark.parametrize("header", ["strict-transport-security", "x-content-type-options",
                                    "content-security-policy", "x-frame-options"])
def test_web_application_sends_security_headers(ui_headers, header):
    assert header in ui_headers, f"{header} is missing from the web application responses"


@pytest.mark.security
@pytest.mark.xfail(reason="BUG-007: the API discloses the web server name and version", strict=False)
def test_api_does_not_disclose_the_server_version(api_headers):
    server = api_headers.get("server", "")
    assert not any(ch.isdigit() for ch in server), f"Server header reveals a version: {server!r}"


@pytest.mark.security
def test_api_does_not_expose_the_technology_stack_in_x_powered_by(api_headers):
    assert "x-powered-by" not in api_headers
