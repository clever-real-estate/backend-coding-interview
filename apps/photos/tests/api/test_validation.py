import pytest

from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import PhotoFactory, PhotographerFactory, PhotoVariantFactory

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Photo Input Validation Tests
# ---------------------------------------------------------------------------


class TestPhotoValidation(BaseAPITest):
    endpoint = "/api/v1/photos/"

    def test_missing_required_fields(self, editor_client):
        resp = editor_client.post(self.endpoint, {}, format="json")
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        attrs = {e["attr"] for e in data["errors"]}
        assert {
            "external_id",
            "original_width",
            "original_height",
            "source_page_url",
            "avg_color",
            "photographer_id",
        }.issubset(attrs)

    def test_invalid_avg_color(self, editor_client):
        photographer = PhotographerFactory()
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 12345,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "not-a-color",
                "photographer_id": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "avg_color" for e in data["errors"])

    def test_invalid_source_page_url(self, editor_client):
        photographer = PhotographerFactory()
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 12345,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "not-a-url",
                "avg_color": "#AABBCC",
                "photographer_id": photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "source_page_url" for e in data["errors"])

    def test_duplicate_external_id(self, editor_client):
        existing = PhotoFactory()
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": existing.external_id,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "#AABBCC",
                "photographer_id": existing.photographer.id,
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "external_id" for e in data["errors"])

    def test_nonexistent_photographer_id(self, editor_client):
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 12345,
                "original_width": 1200,
                "original_height": 800,
                "source_page_url": "http://example.com/photo",
                "avg_color": "#AABBCC",
                "photographer_id": 99999999,
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "photographer_id" for e in data["errors"])


# ---------------------------------------------------------------------------
# Photographer Input Validation Tests
# ---------------------------------------------------------------------------


class TestPhotographerValidation(BaseAPITest):
    endpoint = "/api/v1/photographers/"

    def test_missing_required_fields(self, editor_client):
        resp = editor_client.post(self.endpoint, {}, format="json")
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        attrs = {e["attr"] for e in data["errors"]}
        assert {"external_id", "name", "profile_url"}.issubset(attrs)

    def test_duplicate_external_id(self, editor_client):
        existing = PhotographerFactory()
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": existing.external_id,
                "name": "Duplicate Photographer",
                "profile_url": "http://example.com/photographer",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "external_id" for e in data["errors"])

    def test_invalid_profile_url(self, editor_client):
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 99999,
                "name": "Test Photographer",
                "profile_url": "not-a-url",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "profile_url" for e in data["errors"])

    def test_name_too_long(self, editor_client):
        resp = editor_client.post(
            self.endpoint,
            {
                "external_id": 99999,
                "name": "x" * 256,
                "profile_url": "http://example.com/photographer",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "name" for e in data["errors"])


# ---------------------------------------------------------------------------
# Photo Variant Input Validation Tests
# ---------------------------------------------------------------------------


class TestPhotoVariantValidation(BaseAPITest):
    endpoint = "/api/v1/photos/{photo_id}/variants/"

    def test_missing_required_fields(self, editor_client):
        photo = PhotoFactory()
        resp = editor_client.post(self.endpoint.format(photo_id=photo.id), {}, format="json")
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        attrs = {e["attr"] for e in data["errors"]}
        assert {"variant_type", "image_url"}.issubset(attrs)

    def test_invalid_variant_type(self, editor_client):
        photo = PhotoFactory()
        resp = editor_client.post(
            self.endpoint.format(photo_id=photo.id),
            {
                "variant_type": "not_a_real_type",
                "image_url": "http://example.com/image.jpg",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "variant_type" for e in data["errors"])

    def test_invalid_image_url(self, editor_client):
        photo = PhotoFactory()
        resp = editor_client.post(
            self.endpoint.format(photo_id=photo.id),
            {
                "variant_type": "original",
                "image_url": "not-a-url",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "image_url" for e in data["errors"])

    def test_duplicate_variant_type_for_same_photo(self, editor_client):
        photo = PhotoFactory()
        PhotoVariantFactory(photo=photo, variant_type="original")
        resp = editor_client.post(
            self.endpoint.format(photo_id=photo.id),
            {
                "variant_type": "original",
                "image_url": "http://example.com/image2.jpg",
            },
            format="json",
        )
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"


# ---------------------------------------------------------------------------
# Auth Input Validation Tests
# ---------------------------------------------------------------------------


class TestAuthValidation:
    def test_token_missing_credentials(self, unauthenticated_client):
        resp = unauthenticated_client.post("/api/v1/auth/token/", {}, format="json")
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        attrs = {e["attr"] for e in data["errors"]}
        assert {"username", "password"}.issubset(attrs)

    def test_token_invalid_credentials(self, unauthenticated_client):
        resp = unauthenticated_client.post(
            "/api/v1/auth/token/",
            {"username": "nobody", "password": "wrongpass"},
            format="json",
        )
        assert resp.status_code == 401

    def test_refresh_missing_token(self, unauthenticated_client):
        resp = unauthenticated_client.post("/api/v1/auth/token/refresh/", {}, format="json")
        assert resp.status_code == 400
        data = resp.json()
        assert data["type"] == "validation_error"
        assert any(e["attr"] == "refresh" for e in data["errors"])

    def test_refresh_invalid_token(self, unauthenticated_client):
        resp = unauthenticated_client.post(
            "/api/v1/auth/token/refresh/",
            {"refresh": "not.a.valid.token"},
            format="json",
        )
        assert resp.status_code == 401
