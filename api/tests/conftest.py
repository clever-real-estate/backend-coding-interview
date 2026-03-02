import os

import pytest
import requests as _requests

# Allow overriding the base URL so tests can run from inside or outside the container.
BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")
API_KEY = os.environ.get("API_KEY", "clever_apikey")
AUTH_HEADERS = {"x-api-key": API_KEY}
TIMEOUT = 10  # seconds; prevents smoke tests hanging if the stack is unresponsive


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def auth_headers() -> dict:
    return AUTH_HEADERS


@pytest.fixture(scope="session")
def api(base_url, auth_headers):
    """Thin wrapper that attaches auth headers and base URL to every request."""

    class _Session:
        def get(self, path, **kwargs):
            kwargs.setdefault("headers", auth_headers)
            return _requests.get(f"{base_url}{path}", **kwargs)

    return _Session()
