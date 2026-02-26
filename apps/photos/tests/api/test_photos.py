from datetime import datetime, timedelta

import pytest

from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import PhotoFactory, PhotographerFactory

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class BasePhotoAPITest(BaseAPITest):
    endpoint = "/api/v1/photos/"


# ---------------------------------------------------------------------------
# Ordering Tests
# ---------------------------------------------------------------------------


class TestPhotoOrdering(BasePhotoAPITest):
    @pytest.fixture
    def photos(self):

        base_time = datetime.now()
        return [
            PhotoFactory(
                alt="First",
                original_width=1000,
                original_height=600,
                created_at = base_time
            ),
            PhotoFactory(
                alt="Second",
                original_width=2000,
                original_height=1200,
                created_at = base_time + timedelta(seconds=1)
            ),
            PhotoFactory(
                alt="Third",
                original_width=3000,
                original_height=2400,
                created_at = base_time + timedelta(seconds=2)
            ),
        ]

    def test_order_by_created_at_asc(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?ordering=created_at"))
        assert [p["alt"] for p in data] == ["First", "Second", "Third"]

    def test_order_by_created_at_desc(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?ordering=-created_at"))
        assert [p["alt"] for p in data] == ["Third", "Second", "First"]

    def test_order_by_original_width(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?ordering=original_width"))
        assert [p["original_width"] for p in data] == [1000, 2000, 3000]

    def test_order_by_original_height_desc(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?ordering=-original_height"))
        assert [p["original_height"] for p in data] == [2400, 1200, 600]


# ---------------------------------------------------------------------------
# Filtering Tests
# ---------------------------------------------------------------------------


class TestPhotoFiltering(BasePhotoAPITest):
    @pytest.fixture
    def photographers(self):
        return {
            "alice": PhotographerFactory(name="Alice Johnson"),
            "bob": PhotographerFactory(name="Bob Smith"),
        }

    @pytest.fixture
    def photos(self, photographers):
        return [
            PhotoFactory(
                photographer=photographers["alice"],
                alt="Landscape by Alice",
                original_width=1200,
                original_height=1000,
            ),
            PhotoFactory(
                photographer=photographers["alice"],
                alt="Portrait by Alice",
                original_width=800,
                original_height=600,
            ),
            PhotoFactory(
                photographer=photographers["bob"],
                alt="Landscape by Bob",
                original_width=1500,
                original_height=1200,
            ),
        ]

    def test_filter_by_photographer_id(self, authenticated_client, photographers, photos):
        data = self._results(
            self._get(
                authenticated_client,
                f"?photographer_id={photographers['alice'].id}",
            )
        )
        assert len(data) == 2
        assert all(p["photographer"]["id"] == photographers["alice"].id for p in data)

    def test_filter_by_photographer_name(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?photographer_name=Alice"))
        assert len(data) == 2
        assert all("Alice" in p["photographer"]["name"] for p in data)

    def test_filter_by_width_range(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?min_width=1000&max_width=2000"))
        assert len(data) == 2
        assert all(1000 <= p["original_width"] <= 2000 for p in data)

    def test_filter_by_height_range(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?min_height=900&max_height=1300"))
        assert len(data) == 2
        assert all(900 <= p["original_height"] <= 1300 for p in data)

    def test_filter_by_external_id(self, authenticated_client, photos):
        target_photo = photos[0]
        data = self._results(
            self._get(authenticated_client, f"?external_id={target_photo.external_id}")
        )
        assert len(data) == 1
        assert data[0]["id"] == target_photo.id


# ---------------------------------------------------------------------------
# Search Tests
# ---------------------------------------------------------------------------


class TestPhotoSearch(BasePhotoAPITest):
    @pytest.fixture
    def photographers(self):
        return {
            "alice": PhotographerFactory(name="Alice Johnson"),
            "bob": PhotographerFactory(name="Bob Smith"),
        }

    @pytest.fixture
    def photos(self, photographers):
        PhotoFactory(photographer=photographers["alice"], alt="Sunset at the beach")
        PhotoFactory(photographer=photographers["bob"], alt="Mountain landscape")
        PhotoFactory(photographer=photographers["alice"], alt="Sunset on the mountain")

    def test_search_by_alt(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?search=Sunset"))
        assert len(data) == 2
        assert all("sunset" in p["alt"].lower() for p in data)

    def test_search_case_insensitive(self, authenticated_client):
        PhotoFactory(alt="Beautiful sunrise")
        PhotoFactory(alt="beautiful sunset")

        data = self._results(self._get(authenticated_client, "?search=beautiful"))
        assert len(data) == 2

    def test_search_by_photographer_name(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?search=Bob"))
        assert len(data) == 1
        assert all("Bob" in p["photographer"]["name"] for p in data)


# ---------------------------------------------------------------------------
# Complex Combination Tests
# ---------------------------------------------------------------------------


class TestPhotoComplexQueries(BasePhotoAPITest):
    @pytest.fixture
    def dataset(self):
        alice = PhotographerFactory(name="Alice Johnson")
        bob = PhotographerFactory(name="Bob Smith")

        PhotoFactory(
            photographer=alice,
            alt="Landscape by Alice",
            original_width=1200,
            original_height=1000,
        )
        PhotoFactory(
            photographer=alice,
            alt="Portrait by Alice",
            original_width=800,
            original_height=600,
        )
        PhotoFactory(
            photographer=bob,
            alt="Landscape by Bob",
            original_width=1500,
            original_height=1200,
        )

        return {"alice": alice, "bob": bob}

    def test_search_filter_and_order_combined(self, authenticated_client, dataset):
        data = self._results(
            self._get(
                authenticated_client,
                f"?photographer_id={dataset['alice'].id}"
                "&search=Landscape"
                "&min_width=1000"
                "&max_width=2000"
                "&ordering=original_width",
            )
        )

        assert len(data) == 1
        assert data[0]["alt"] == "Landscape by Alice"
        assert data[0]["photographer"]["id"] == dataset["alice"].id


# ---------------------------------------------------------------------------
# Pagination Tests
# ---------------------------------------------------------------------------


class TestPhotoPagination(BasePhotoAPITest):
    @pytest.fixture
    def photos(self):
        return [PhotoFactory() for _ in range(25)]

    def test_default_pagination(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client))
        assert len(data) == 20  # Default page size

    def test_custom_page_size(self, authenticated_client, photos):
        data = self._results(self._get(authenticated_client, "?page_size=10"))
        assert len(data) == 10

    def test_page_navigation(self, authenticated_client, photos):
        first_page = self._results(self._get(authenticated_client))
        second_page = self._results(self._get(authenticated_client, "?page=2"))

        assert len(first_page) == 20
        assert len(second_page) == 5
        # no ids in first page are in second page
        assert not {p["id"] for p in first_page} & {p["id"] for p in second_page}


# ---------------------------------------------------------------------------
# CRUD Tests
# ---------------------------------------------------------------------------


class TestPhotoCRUD(BasePhotoAPITest):
    @pytest.fixture
    def photographer(self):
        return PhotographerFactory()

    @pytest.fixture
    def photos(self, photographer):
        return [PhotoFactory(photographer=photographer) for _ in range(3)]

    def test_create_photo(self, editor_client, photographer):
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 99999,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "#AABBCC",
                "alt": "Test photo",
                "photographer": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["external_id"] == 99999
        assert data["original_width"] == 1200
        assert data["original_height"] == 800
        assert data["source_page_url"] == "http://example.com/photo"
        assert data["avg_color"] == "#AABBCC"
        assert data["alt"] == "Test photo"
        assert data["photographer"]["id"] == photographer.id

    # Read is well covered by other tests, so skipping it here

    def test_partial_update_photo(self, editor_client, photos):
        existing_photo = photos[0]
        resp = editor_client.patch(
            f"{self.endpoint}{existing_photo.id}/",
            {
                "alt": "Updated alt text",
                "original_width": 2000,
            },
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == existing_photo.id
        assert data["alt"] == "Updated alt text"
        assert data["original_width"] == 2000

    def test_full_update_photo(self, editor_client, photos, photographer):
        existing_photo = photos[0]
        resp = editor_client.put(
            f"{self.endpoint}{existing_photo.id}/",
            {
                "external_id": existing_photo.external_id,
                "original_width": 1500,
                "original_height": 1000,
                "source_page_url": existing_photo.source_page_url,
                "avg_color": existing_photo.avg_color,
                "alt": "Completely updated photo",
                "photographer": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == existing_photo.id
        assert data["alt"] == "Completely updated photo"
        assert data["original_width"] == 1500
        assert data["original_height"] == 1000
        assert data["photographer"]["id"] == photographer.id

    def test_delete_photo(self, editor_client, photos):
        photo_to_delete = photos[0]
        resp = editor_client.delete(f"{self.endpoint}{photo_to_delete.id}/")
        assert resp.status_code == 204

        # Verify it no longer exists
        get_resp = editor_client.get(f"{self.endpoint}{photo_to_delete.id}/")
        assert get_resp.status_code == 404


# ---------------------------------------------------------------------------
# Authentication & Authorization Tests
# ---------------------------------------------------------------------------


class TestPhotoRBAC(BasePhotoAPITest):
    @pytest.fixture
    def photographer(self):
        return PhotographerFactory()

    @pytest.fixture
    def photo(self, photographer):
        return PhotoFactory(photographer=photographer)

    def test_user_can_read_list(self, user_client, photo):
        response = self._get(user_client)
        assert response.status_code == 200

    def test_user_cannot_create(self, user_client, photographer):
        resp = user_client.post(
            self.endpoint,
            {
                "external_id": 12345,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "#AABBCC",
                "alt": "Read only user",
                "photographer": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 403

    def test_user_cannot_update(self, user_client, photo):
        resp = user_client.patch(
            f"{self.endpoint}{photo.id}/",
            {"alt": "Blocked"},
            format="json",
        )
        assert resp.status_code == 403

    def test_user_cannot_delete(self, user_client, photo):
        resp = user_client.delete(f"{self.endpoint}{photo.id}/")
        assert resp.status_code == 403

    def test_editor_can_create(self, editor_client, photographer):
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 67890,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "#AABBCC",
                "alt": "Editor user",
                "photographer": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 201

    def test_editor_can_update(self, editor_client, photo):
        resp = editor_client.patch(
            f"{self.endpoint}{photo.id}/",
            {"alt": "Updated by editor"},
            format="json",
        )
        assert resp.status_code == 200

    def test_editor_can_delete(self, editor_client, photo):
        resp = editor_client.delete(f"{self.endpoint}{photo.id}/")
        assert resp.status_code == 204
