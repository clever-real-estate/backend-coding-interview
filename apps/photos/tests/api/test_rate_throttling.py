"""
Throttle tests.

Every scope is set to 5/min in test settings, so all tests share a single
THROTTLE_LIMIT constant.  The autouse ``clear_cache`` fixture guarantees a
clean slate before (and after) every test case.
"""

import pytest

pytestmark = pytest.mark.django_db

THROTTLE_LIMIT = 5  # matches all scopes overridden in config/settings/test.py


# ---------------------------------------------------------------------------
# Auth endpoints
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "url,payload",
    [
        ("/api/v1/auth/token/", {"username": "bad_username", "password": "bad_password"}),
        ("/api/v1/auth/token/refresh/", {"refresh": "not.a.valid.token"}),
    ],
    ids=["obtain_token", "refresh_token"],
)
class TestAuthThrottle:
    """Each auth endpoint fires 429 after its own independent 5/min limit."""

    def test_fires_after_limit(self, unauthenticated_client, url, payload):
        for _ in range(THROTTLE_LIMIT):
            assert unauthenticated_client.post(url, payload).status_code == 401
        assert unauthenticated_client.post(url, payload).status_code == 429


# ---------------------------------------------------------------------------
# Resource endpoints
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "/api/v1/photos/",
        "/api/v1/photographers/",
        "/api/v1/import-jobs/",
    ],
    ids=["photos", "photographers", "import_jobs"],
)
class TestResourceThrottle:
    """Each resource group fires 429 after its own independent 5/min limit."""

    def test_fires_after_limit(self, editor_client, url):
        for _ in range(THROTTLE_LIMIT):
            assert editor_client.get(url).status_code == 200
        assert editor_client.get(url).status_code == 429


# ---------------------------------------------------------------------------
# Username isolation — obtain_token
# ---------------------------------------------------------------------------


class TestObtainTokenIsolation:
    """ObtainTokenThrottle keys on submitted username, not source IP."""

    URL = "/api/v1/auth/token/"

    def test_username_buckets_are_independent(self, unauthenticated_client):
        # Exhaust user_a's bucket from this IP.
        for _ in range(THROTTLE_LIMIT):
            unauthenticated_client.post(self.URL, {"username": "user_a", "password": "x"})
        assert (
            unauthenticated_client.post(
                self.URL, {"username": "user_a", "password": "x"}
            ).status_code
            == 429
        )

        # user_b has its own clean bucket even though it's the same source IP.
        assert (
            unauthenticated_client.post(
                self.URL, {"username": "user_b", "password": "x"}
            ).status_code
            == 401
        )


# ---------------------------------------------------------------------------
# Per-user isolation — resource endpoints
# ---------------------------------------------------------------------------


class TestResourceUserIsolation:
    """Resource throttles key on user PK — different users have separate buckets."""

    def test_user_buckets_are_independent(self, editor_client, second_editor_client):
        # Exhaust editor's photos bucket.
        for _ in range(THROTTLE_LIMIT):
            editor_client.get("/api/v1/photos/")
        assert editor_client.get("/api/v1/photos/").status_code == 429

        # editor2 is a different user — their bucket is untouched.
        assert second_editor_client.get("/api/v1/photos/").status_code == 200


# ---------------------------------------------------------------------------
# Scope independence — exhausting one bucket must not bleed into another
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "exhaust_url,probe_url",
    [
        ("/api/v1/photos/", "/api/v1/photographers/"),
        ("/api/v1/photos/", "/api/v1/import-jobs/"),
        ("/api/v1/photographers/", "/api/v1/photos/"),
        ("/api/v1/photographers/", "/api/v1/import-jobs/"),
        ("/api/v1/import-jobs/", "/api/v1/photos/"),
        ("/api/v1/import-jobs/", "/api/v1/photographers/"),
    ],
    ids=[
        "photos→photographers",
        "photos→import_jobs",
        "photographers→photos",
        "photographers→import_jobs",
        "import_jobs→photos",
        "import_jobs→photographers",
    ],
)
class TestResourceScopeIndependence:
    """Exhausting one resource scope must not throttle requests to another."""

    def test_scopes_do_not_bleed(self, editor_client, exhaust_url, probe_url):
        for _ in range(THROTTLE_LIMIT):
            editor_client.get(exhaust_url)
        assert editor_client.get(exhaust_url).status_code == 429
        assert editor_client.get(probe_url).status_code == 200


class TestAuthDoesNotBleedIntoResources:
    """Auth throttles and resource throttles are completely separate."""

    def test_obtain_token_throttle_does_not_affect_resource_endpoints(
        self, unauthenticated_client, editor_client
    ):
        # Exhaust obtain_token for a username from the unauthenticated client.
        for _ in range(THROTTLE_LIMIT):
            unauthenticated_client.post(
                "/api/v1/auth/token/", {"username": "victim", "password": "x"}
            )
        assert (
            unauthenticated_client.post(
                "/api/v1/auth/token/", {"username": "victim", "password": "x"}
            ).status_code
            == 429
        )

        # The authenticated editor's resource buckets are completely unaffected.
        assert editor_client.get("/api/v1/photos/").status_code == 200
        assert editor_client.get("/api/v1/photographers/").status_code == 200
        assert editor_client.get("/api/v1/import-jobs/").status_code == 200


class TestNestedResourceScopeDependence:
    """Throttling a parent resource must also throttle its nested sub-resource."""

    def test_photos_and_variants_scopes_share_bucket(self, editor_client):
        for _ in range(THROTTLE_LIMIT):
            editor_client.get("/api/v1/photos/")
        assert editor_client.get("/api/v1/photos/").status_code == 429
        assert editor_client.get("/api/v1/photos/1/variants/").status_code == 429
