from datetime import datetime, timedelta

import pytest

from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import PhotographerFactory

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class BasePhotographerAPITest(BaseAPITest):
    endpoint = "/api/v1/photographers/"


PHOTOGRAPHER_COMMON_CREATE_PAYLOAD = {
    "external_id": 99999,
    "profile_url": "http://example.com/photographer",
    "name": "Test Photographer",
}


# ---------------------------------------------------------------------------
# Ordering Tests
# ---------------------------------------------------------------------------


class TestPhotographerOrdering(BasePhotographerAPITest):
    @pytest.fixture
    def photographers(self):
        base_time = datetime.now()
        return [
            PhotographerFactory(name="First", created_at=base_time),
            PhotographerFactory(name="Second", created_at=base_time + timedelta(seconds=1)),
            PhotographerFactory(name="Third", created_at=base_time + timedelta(seconds=2)),
        ]

    def test_order_by_created_at_asc(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client, "?ordering=created_at"))
        assert [p["name"] for p in data] == ["First", "Second", "Third"]

    def test_order_by_created_at_desc(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client, "?ordering=-created_at"))
        assert [p["name"] for p in data] == ["Third", "Second", "First"]


# ---------------------------------------------------------------------------
# Filtering Tests
# ---------------------------------------------------------------------------


class TestPhotographerFiltering(BasePhotographerAPITest):
    @pytest.fixture
    def photographers(self):
        return {
            "alice": PhotographerFactory(name="Alice Johnson"),
            "bob": PhotographerFactory(name="Bob Smith"),
        }

    def test_filter_by_external_id(self, authenticated_client, photographers):
        data = self._results(
            self._get(
                authenticated_client,
                f"?external_id={photographers['alice'].external_id}",
            )
        )
        assert len(data) == 1
        assert data[0]["id"] == photographers["alice"].id

    def test_filter_by_name(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client, "?name=Bob"))
        assert len(data) == 1
        assert data[0]["id"] == photographers["bob"].id


# ---------------------------------------------------------------------------
# Search Tests
# ---------------------------------------------------------------------------


class TestPhotographerSearch(BasePhotographerAPITest):
    @pytest.fixture
    def photographers(self):
        return {
            "alice": PhotographerFactory(name="Alice Johnson"),
            "bob": PhotographerFactory(name="Bob Smith"),
        }

    def test_search_by_name(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client, "?search=Alice"))
        assert len(data) == 1
        assert data[0]["id"] == photographers["alice"].id


# ---------------------------------------------------------------------------
# Pagination Tests
# ---------------------------------------------------------------------------


class TestPhotographerPagination(BasePhotographerAPITest):
    @pytest.fixture
    def photographers(self):
        return [PhotographerFactory() for _ in range(25)]

    def test_default_pagination(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client))
        assert len(data) == 20  # Default page size

    def test_custom_page_size(self, authenticated_client, photographers):
        data = self._results(self._get(authenticated_client, "?page_size=10"))
        assert len(data) == 10

    def test_page_navigation(self, authenticated_client, photographers):
        first_page = self._results(self._get(authenticated_client))
        second_page = self._results(self._get(authenticated_client, "?page=2"))

        assert len(first_page) == 20
        assert len(second_page) == 5
        # no ids in first page are in second page
        assert not {p["id"] for p in first_page} & {p["id"] for p in second_page}


# ---------------------------------------------------------------------------
# CRUD Tests
# ---------------------------------------------------------------------------


class TestPhotographerCRUD(BasePhotographerAPITest):
    @pytest.fixture
    def photographer(self):
        return PhotographerFactory()

    def test_create_photographer(self, editor_client):
        resp = editor_client.post(
            self.endpoint,
            PHOTOGRAPHER_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == PHOTOGRAPHER_COMMON_CREATE_PAYLOAD["name"]
        assert data["external_id"] == PHOTOGRAPHER_COMMON_CREATE_PAYLOAD["external_id"]
        assert data["profile_url"] == PHOTOGRAPHER_COMMON_CREATE_PAYLOAD["profile_url"]

    # Read is well covered by other tests, so skipping it here

    def test_partial_update_photographer(self, editor_client, photographer):
        existing_photographer = photographer
        resp = editor_client.patch(
            f"{self.endpoint}{existing_photographer.id}/",
            {
                "name": "Updated Photographer",
                "profile_url": "http://example.com/updated_photographer",
            },
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == existing_photographer.id
        assert data["name"] == "Updated Photographer"
        assert data["profile_url"] == "http://example.com/updated_photographer"

    def test_full_update_photographer(self, editor_client, photographer):
        existing_photographer = photographer
        resp = editor_client.put(
            f"{self.endpoint}{existing_photographer.id}/",
            {
                "external_id": existing_photographer.external_id,
                "name": "Completely updated photographer",
                "id": photographer.id,
                "profile_url": "http://example.com/updated_photographer",
            },
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == existing_photographer.id
        assert data["external_id"] == existing_photographer.external_id
        assert data["name"] == "Completely updated photographer"
        assert data["profile_url"] == "http://example.com/updated_photographer"

    def test_delete_photographer(self, editor_client, photographer):
        photographer_to_delete = photographer
        resp = editor_client.delete(f"{self.endpoint}{photographer_to_delete.id}/")
        assert resp.status_code == 204

        # Verify it no longer exists
        get_resp = editor_client.get(f"{self.endpoint}{photographer_to_delete.id}/")
        assert get_resp.status_code == 404


# ---------------------------------------------------------------------------
# Authentication & Authorization Tests
# ---------------------------------------------------------------------------


class TestPhotographerRBAC(BasePhotographerAPITest):
    @pytest.fixture
    def photographer(self):
        return PhotographerFactory()

    def test_user_can_read_list(self, user_client, photographer):
        response = self._get(user_client)
        assert response.status_code == 200

    def test_user_cannot_create(self, user_client, photographer):
        resp = user_client.post(
            self.endpoint,
            PHOTOGRAPHER_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 403

    def test_user_cannot_update(self, user_client, photographer):
        resp = user_client.patch(
            f"{self.endpoint}{photographer.id}/",
            {"name": "Blocked"},
            format="json",
        )
        assert resp.status_code == 403

    def test_user_cannot_delete(self, user_client, photographer):
        resp = user_client.delete(f"{self.endpoint}{photographer.id}/")
        assert resp.status_code == 403

    def test_editor_can_create(self, editor_client, photographer):
        resp = editor_client.post(
            self.endpoint,
            PHOTOGRAPHER_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 201

    def test_editor_can_update(self, editor_client, photographer):
        resp = editor_client.patch(
            f"{self.endpoint}{photographer.id}/",
            {"name": "Updated by editor"},
            format="json",
        )
        assert resp.status_code == 200

    def test_editor_can_delete(self, editor_client, photographer):
        resp = editor_client.delete(f"{self.endpoint}{photographer.id}/")
        assert resp.status_code == 204

