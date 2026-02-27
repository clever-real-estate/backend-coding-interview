from datetime import timedelta

import pytest
from django.utils import timezone

from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import PhotoFactory, PhotoVariantFactory

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class BasePhotoVariantAPITest(BaseAPITest):
    endpoint = "/api/v1/photos/{photo_id}/variants/"

    def populate_endpoint_photo_id(self, photo_id):
        self.endpoint = self.endpoint.format(photo_id=photo_id)


PHOTO_VARIANT_COMMON_CREATE_PAYLOAD = {
    "variant_type": "portrait",
    "image_url": "https://example.com/portrait.jpg",
}
PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD = {
    "variant_type": "landscape",
}
PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD = {
    "variant_type": "landscape",
    "image_url": "https://example.com/landscape.jpg",
}


# ---------------------------------------------------------------------------
# Ordering Tests
# ---------------------------------------------------------------------------


class TestPhotoVariantOrdering(BasePhotoVariantAPITest):
    @pytest.fixture
    def variants(self):
        photo = PhotoFactory()
        base_time = timezone.now()
        variants = [
            PhotoVariantFactory(
                photo=photo,
                variant_type="original",
            ),
            PhotoVariantFactory(
                photo=photo,
                variant_type="large",
            ),
            PhotoVariantFactory(
                photo=photo,
                variant_type="medium",
            ),
        ]
        for i, variant in enumerate(variants):
            variant.created_at = base_time + timedelta(seconds=1 * i)
            variant.save()
        return variants

    def test_order_by_created_at_asc(self, authenticated_client, variants):
        self.endpoint = self.endpoint.format(photo_id=variants[0].photo.id)
        data = self._get(authenticated_client, "?ordering=created_at").json()
        assert [v["variant_type"] for v in data] == ["original", "large", "medium"]

    def test_order_by_created_at_desc(self, authenticated_client, variants):
        self.endpoint = self.endpoint.format(photo_id=variants[0].photo.id)
        data = self._get(authenticated_client, "?ordering=-created_at").json()
        assert [v["variant_type"] for v in data] == ["medium", "large", "original"]


# ---------------------------------------------------------------------------
# CRUD Tests
# ---------------------------------------------------------------------------


class TestPhotoVariantCRUD(BasePhotoVariantAPITest):
    @pytest.fixture
    def photo(self):
        return PhotoFactory()

    @pytest.fixture
    def variant(self, photo):
        return PhotoVariantFactory(photo=photo, variant_type="portrait")

    def test_create_photo_variant(self, editor_client, photo):
        resp = editor_client.post(
            self.endpoint.format(photo_id=photo.id),
            PHOTO_VARIANT_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["variant_type"] == PHOTO_VARIANT_COMMON_CREATE_PAYLOAD["variant_type"]
        assert data["image_url"] == PHOTO_VARIANT_COMMON_CREATE_PAYLOAD["image_url"]

    # Read is covered by other tests, so skipping it here

    def test_partial_update_photo_variant(self, editor_client, variant):
        resp = editor_client.patch(
            f"{self.endpoint.format(photo_id=variant.photo.id)}{variant.id}/",
            PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == variant.id
        assert data["variant_type"] == PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD["variant_type"]
        assert data["image_url"] == variant.image_url  # Unchanged

    def test_full_update_photo_variant(self, editor_client, variant):
        resp = editor_client.put(
            f"{self.endpoint.format(photo_id=variant.photo.id)}{variant.id}/",
            {"id": variant.id, **PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD},
            format="json",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == variant.id
        assert data["variant_type"] == PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD["variant_type"]
        assert data["image_url"] == PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD["image_url"]
        variant.refresh_from_db()
        assert variant.variant_type == PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD["variant_type"]
        assert variant.image_url == PHOTO_VARIANT_COMMON_FULL_UPDATE_PAYLOAD["image_url"]

    def test_delete_photo_variant(self, editor_client, variant):
        variant_to_delete = variant
        resp = editor_client.delete(
            f"{self.endpoint.format(photo_id=variant_to_delete.photo.id)}{variant_to_delete.id}/"
        )
        assert resp.status_code == 204

        # Verify it no longer exists
        get_resp = editor_client.get(
            f"{self.endpoint.format(photo_id=variant_to_delete.photo.id)}{variant_to_delete.id}/"
        )
        assert get_resp.status_code == 404

    def test_404_for_nonexistent_photo(self, authenticated_client):
        resp = authenticated_client.get(self.endpoint.format(photo_id=99999))
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Authentication & Authorization Tests
# ---------------------------------------------------------------------------


class TestPhotoVariantRBAC(BasePhotoVariantAPITest):
    @pytest.fixture
    def photo(self):
        return PhotoFactory()

    @pytest.fixture
    def variant(self, photo):
        return PhotoVariantFactory(photo=photo, variant_type="portrait")

    def test_user_can_read_list(self, user_client, photo, variant):
        self.populate_endpoint_photo_id(photo.id)
        response = self._get(user_client)
        assert response.status_code == 200

    def test_user_cannot_create(self, user_client, photo, variant):
        self.populate_endpoint_photo_id(photo.id)
        resp = user_client.post(
            self.endpoint,
            PHOTO_VARIANT_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 403

    def test_user_cannot_update(self, user_client, photo, variant):
        resp = user_client.patch(
            f"{self.endpoint.format(photo_id=photo.id)}{variant.id}/",
            PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 403
        variant.refresh_from_db()
        assert variant.variant_type != PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD["variant_type"]

    def test_user_cannot_delete(self, user_client, photo, variant):
        resp = user_client.delete(f"{self.endpoint.format(photo_id=photo.id)}{variant.id}/")
        assert resp.status_code == 403

    def test_editor_can_create(self, editor_client, photo):
        self.populate_endpoint_photo_id(photo.id)
        resp = editor_client.post(
            self.endpoint,
            PHOTO_VARIANT_COMMON_CREATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 201

    def test_editor_can_update(self, editor_client, photo, variant):
        resp = editor_client.patch(
            f"{self.endpoint.format(photo_id=photo.id)}{variant.id}/",
            PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD,
            format="json",
        )
        assert resp.status_code == 200
        assert (
            resp.json()["variant_type"]
            == PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD["variant_type"]
        )
        variant.refresh_from_db()
        assert variant.variant_type == PHOTO_VARIANT_COMMON_PARTIAL_UPDATE_PAYLOAD["variant_type"]

    def test_editor_can_delete(self, editor_client, photo, variant):
        resp = editor_client.delete(f"{self.endpoint.format(photo_id=photo.id)}{variant.id}/")
        assert resp.status_code == 204
