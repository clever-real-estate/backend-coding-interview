import pytest

from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import (
    ImportJobErrorFactory,
    ImportJobFactory,
    PhotoFactory,
)

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class BaseImportJobErrorsTest(BaseAPITest):
    @pytest.fixture
    def import_job(self):
        return ImportJobFactory()

    def endpoint(self, import_job_id, suffix=""):
        return f"/api/v1/import-jobs/{import_job_id}/errors/{suffix}"


class BaseImportJobPhotosTest(BaseAPITest):
    @pytest.fixture
    def import_job(self):
        return ImportJobFactory()

    def endpoint(self, import_job_id, suffix=""):
        return f"/api/v1/import-jobs/{import_job_id}/photos/{suffix}"


# ---------------------------------------------------------------------------
# /import-jobs/{id}/errors/
# ---------------------------------------------------------------------------


class TestImportJobErrors(BaseImportJobErrorsTest):
    def test_returns_errors_for_job(self, editor_client, import_job):
        errors = ImportJobErrorFactory.create_batch(3, import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        data = resp.json()["results"]
        assert len(data) == 3
        assert {e["id"] for e in data} == {e.id for e in errors}

    def test_does_not_return_other_jobs_errors(self, editor_client, import_job):
        other_job = ImportJobFactory()
        ImportJobErrorFactory.create_batch(2, import_job=other_job)
        ImportJobErrorFactory(import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        data = resp.json()["results"]
        assert len(data) == 1

    def test_response_shape(self, editor_client, import_job):
        error = ImportJobErrorFactory(
            import_job=import_job, csv_row_number=5, error_message="bad row"
        )
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        item = resp.json()["results"][0]
        assert item["id"] == error.id
        assert item["csv_row_number"] == 5
        assert item["error_message"] == "bad row"
        assert "external_id" in item
        assert "created_at" in item

    def test_ordered_by_csv_row_number(self, editor_client, import_job):
        ImportJobErrorFactory(import_job=import_job, csv_row_number=10)
        ImportJobErrorFactory(import_job=import_job, csv_row_number=2)
        ImportJobErrorFactory(import_job=import_job, csv_row_number=6)
        resp = editor_client.get(self.endpoint(import_job.id))
        rows = [e["csv_row_number"] for e in resp.json()["results"]]
        assert rows == sorted(rows)

    def test_returns_empty_list_when_no_errors(self, editor_client, import_job):
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        assert resp.json()["results"] == []

    def test_404_for_nonexistent_import_job(self, editor_client):
        resp = editor_client.get(self.endpoint(99999))
        assert resp.status_code == 404

    def test_non_editor_cannot_access(self, user_client, import_job):
        resp = user_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 403

    def test_unauthenticated_cannot_access(self, unauthenticated_client, import_job):
        resp = unauthenticated_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 401

    def test_pagination(self, editor_client, import_job):
        ImportJobErrorFactory.create_batch(25, import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        assert len(resp.json()["results"]) == 20  # default page size


class TestImportJobErrorsDisallowMutations(BaseImportJobErrorsTest):
    def test_post_is_not_allowed(self, editor_client, import_job):
        resp = editor_client.post(self.endpoint(import_job.id), {}, format="json")
        assert resp.status_code == 405

    def test_no_detail_page(self, editor_client, import_job):
        error = ImportJobErrorFactory(import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id, suffix=f"{error.id}/"))
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# /import-jobs/{id}/photos/
# ---------------------------------------------------------------------------


class TestImportJobPhotos(BaseImportJobPhotosTest):
    def test_returns_photos_for_job(self, editor_client, import_job):
        photos = PhotoFactory.create_batch(3, import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        data = resp.json()["results"]
        assert len(data) == 3
        assert {p["id"] for p in data} == {p.id for p in photos}

    def test_does_not_return_other_jobs_photos(self, editor_client, import_job):
        other_job = ImportJobFactory()
        PhotoFactory.create_batch(2, import_job=other_job)
        PhotoFactory(import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        data = resp.json()["results"]
        assert len(data) == 1

    def test_response_shape(self, editor_client, import_job):
        PhotoFactory(import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        item = resp.json()["results"][0]
        for field in (
            "id",
            "external_id",
            "original_width",
            "original_height",
            "photographer",
            "variants",
        ):
            assert field in item

    def test_returns_empty_list_when_no_photos(self, editor_client, import_job):
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        assert resp.json()["results"] == []

    def test_404_for_nonexistent_import_job(self, editor_client):
        resp = editor_client.get(self.endpoint(99999))
        assert resp.status_code == 404

    def test_non_editor_cannot_access(self, user_client, import_job):
        resp = user_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 403

    def test_unauthenticated_cannot_access(self, unauthenticated_client, import_job):
        resp = unauthenticated_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 401

    def test_pagination(self, editor_client, import_job):
        PhotoFactory.create_batch(25, import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id))
        assert resp.status_code == 200
        assert len(resp.json()["results"]) == 20  # default page size


class TestImportJobPhotosDisallowMutations(BaseImportJobPhotosTest):
    def test_post_is_not_allowed(self, editor_client, import_job):
        resp = editor_client.post(self.endpoint(import_job.id), {}, format="json")
        assert resp.status_code == 405

    def test_no_detail_page(self, editor_client, import_job):
        photo = PhotoFactory(import_job=import_job)
        resp = editor_client.get(self.endpoint(import_job.id, suffix=f"{photo.id}/"))
        assert resp.status_code == 404
