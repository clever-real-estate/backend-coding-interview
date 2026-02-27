import json
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.photos.models import ImportJob, ImportJobError
from apps.photos.tests.conftest import BaseAPITest
from apps.photos.tests.factories import ImportJobFactory

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class BaseImportJobAPITest(BaseAPITest):
    endpoint = "/api/v1/import-jobs/"


# ---------------------------------------------------------------------------
# Ordering Tests
# ---------------------------------------------------------------------------


class TestImportJobOrdering(BaseImportJobAPITest):
    @pytest.fixture
    def import_jobs(self):

        base_time = timezone.now()
        jobs = [
            ImportJobFactory(
                status=ImportJob.Status.PENDING,
            ),
            ImportJobFactory(
                status=ImportJob.Status.PROCESSING,
            ),
            ImportJobFactory(
                status=ImportJob.Status.COMPLETE,
            ),
        ]
        for i, job in enumerate(jobs):
            job.created_at = base_time + timedelta(minutes=10 * i)
            job.save()
        return jobs

    def test_order_by_created_at_asc(self, editor_client, import_jobs):
        data = self._results(self._get(editor_client, "?ordering=created_at"))
        assert [j["status"] for j in data] == [
            ImportJob.Status.PENDING,
            ImportJob.Status.PROCESSING,
            ImportJob.Status.COMPLETE,
        ]

    def test_order_by_created_at_desc(self, editor_client, import_jobs):
        data = self._results(self._get(editor_client, "?ordering=-created_at"))
        assert [j["status"] for j in data] == [
            ImportJob.Status.COMPLETE,
            ImportJob.Status.PROCESSING,
            ImportJob.Status.PENDING,
        ]


# ---------------------------------------------------------------------------
# Filtering Tests
# ---------------------------------------------------------------------------


class TestImportJobFiltering(BaseImportJobAPITest):
    @pytest.fixture
    def import_jobs(self):
        return [
            ImportJobFactory(status=ImportJob.Status.PENDING, error_count=0),
            ImportJobFactory(status=ImportJob.Status.PROCESSING, error_count=0),
        ]

    def test_filter_by_status(self, editor_client, import_jobs):
        data = self._results(
            self._get(
                editor_client,
                f"?status={ImportJob.Status.PENDING}",
            )
        )
        assert len(data) == 1
        assert all(j["status"] == ImportJob.Status.PENDING for j in data)

    def test_filter_by_min_error_count(self, editor_client, import_jobs):
        # Create an additional job with errors
        error_job = ImportJobFactory(status=ImportJob.Status.FAILED, error_count=5)

        data = self._results(
            self._get(
                editor_client,
                "?min_error_count=1",
            )
        )
        assert len(data) == 1
        assert data[0]["id"] == error_job.id


# ---------------------------------------------------------------------------
# Pagination Tests
# ---------------------------------------------------------------------------


class TestImportJobPagination(BaseImportJobAPITest):
    @pytest.fixture
    def import_jobs(self):
        return [ImportJobFactory() for _ in range(25)]

    def test_default_pagination(self, editor_client, import_jobs):
        data = self._results(self._get(editor_client))
        assert len(data) == 20  # Default page size

    def test_custom_page_size(self, editor_client, import_jobs):
        data = self._results(self._get(editor_client, "?page_size=10"))
        assert len(data) == 10

    def test_page_navigation(self, editor_client, import_jobs):
        first_page = self._results(self._get(editor_client))
        second_page = self._results(self._get(editor_client, "?page=2"))

        assert len(first_page) == 20
        assert len(second_page) == 5
        # no ids in first page are in second page
        assert not {p["id"] for p in first_page} & {p["id"] for p in second_page}


# ---------------------------------------------------------------------------
# Upload Tests
# ---------------------------------------------------------------------------


class TestImportJobUploadCSV(BaseImportJobAPITest):
    def test_import_valid_csv(self, editor_client, valid_csv):
        resp = editor_client.post(
            self.endpoint,
            data=valid_csv.read(),
            content_type="text/csv",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == ImportJob.Status.COMPLETE
        assert data["error_count"] == 0
        assert data["total_rows"] > 0
        assert data["processed_rows"] > 0

    def test_import_csv_with_row_errors(self, editor_client, csv_with_row_errors):
        resp = editor_client.post(
            self.endpoint,
            data=csv_with_row_errors.read(),
            content_type="text/csv",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == ImportJob.Status.FAILED
        assert data["error_count"] > 0
        assert data["total_rows"] > 0
        assert data["processed_rows"] > 0
        # assert it created ImportJobError records for each error row
        assert (
            ImportJobError.objects.filter(import_job_id=data["id"]).count() == data["error_count"]
        )

    def test_import_csv_with_invalid_columns(self, editor_client, csv_invalid_columns):
        resp = editor_client.post(
            self.endpoint,
            data=csv_invalid_columns.read(),
            content_type="text/csv",
        )
        assert resp.status_code == 400
        data = resp.json()
        data_str = json.dumps(data)
        assert "Missing required columns" in data_str

    def test_import_valid_csv_creates_import_job(self, editor_client, valid_csv):
        resp = editor_client.post(
            self.endpoint,
            data=valid_csv.read(),
            content_type="text/csv",
        )
        assert resp.status_code == 201
        assert ImportJob.objects.count() == 1

    def test_import_empty_csv(self, editor_client, empty_csv):
        resp = editor_client.post(
            self.endpoint,
            data=empty_csv.read(),
            content_type="text/csv",
        )
        data = resp.json()
        data_str = json.dumps(data)
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {data_str}"
        assert "No file was submitted" in data_str

    def test_import_non_csv_file(self, editor_client, empty_xlsx_file):
        resp = editor_client.post(
            self.endpoint,
            data=empty_xlsx_file.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        data = resp.json()
        data_str = json.dumps(data)
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {data_str}"
        assert "malformed" in data_str


# ---------------------------------------------------------------------------
# CRUD Tests
# ---------------------------------------------------------------------------


class TestImportJobCRUD(BaseImportJobAPITest):
    @pytest.fixture
    def import_job(self):
        return ImportJobFactory()

    def test_retrieve_import_job(self, editor_client, import_job):
        resp = editor_client.get(f"{self.endpoint}{import_job.id}/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == import_job.id
        assert data["status"] == import_job.status
        assert data["total_rows"] == import_job.total_rows
        assert data["processed_rows"] == import_job.processed_rows
        assert data["error_count"] == import_job.error_count

    # List is covered by other tests, so skipping it here

    # no one can update or delete import jobs, so skipping those tests here as well (covered in RBAC tests)


# ---------------------------------------------------------------------------
# Authentication & Authorization Tests
# ---------------------------------------------------------------------------


class TestImportJobRBAC(BaseImportJobAPITest):
    @pytest.fixture
    def import_job(self):
        return ImportJobFactory()

    def test_user_cannot_read_list(self, user_client, import_job):
        response = self._get(user_client)
        assert response.status_code == 403

    def test_user_cannot_upload(self, user_client, valid_csv):
        resp = user_client.post(
            self.endpoint,
            data=valid_csv.read(),
            content_type="text/csv",
        )
        assert resp.status_code == 403

    # Import jobs are read/create only — mutations return 405 for editors,
    # 403 for non-editors (permission check fires before method dispatch).
    def test_editor_cannot_partial_update(self, editor_client, import_job):
        resp = editor_client.patch(
            f"{self.endpoint}{import_job.id}/",
            {"status": ImportJob.Status.FAILED},
            format="json",
        )
        assert resp.status_code == 405

    def test_editor_cannot_full_update(self, editor_client, import_job):
        resp = editor_client.put(
            f"{self.endpoint}{import_job.id}/",
            {
                "status": ImportJob.Status.FAILED,
                "total_rows": 10,
                "processed_rows": 0,
                "error_count": 10,
            },
            format="json",
        )
        assert resp.status_code == 405

    def test_editor_cannot_delete(self, editor_client, import_job):
        resp = editor_client.delete(f"{self.endpoint}{import_job.id}/")
        assert resp.status_code == 405

    def test_non_editor_cannot_partial_update(self, user_client, import_job):
        resp = user_client.patch(
            f"{self.endpoint}{import_job.id}/",
            {"status": ImportJob.Status.FAILED},
            format="json",
        )
        assert resp.status_code == 403

    def test_non_editor_cannot_full_update(self, user_client, import_job):
        resp = user_client.put(
            f"{self.endpoint}{import_job.id}/",
            {
                "status": ImportJob.Status.FAILED,
                "total_rows": 10,
                "processed_rows": 0,
                "error_count": 10,
            },
            format="json",
        )
        assert resp.status_code == 403

    def test_non_editor_cannot_delete(self, user_client, import_job):
        resp = user_client.delete(f"{self.endpoint}{import_job.id}/")
        assert resp.status_code == 403

    # def test_editor_can_create is already covered by the TestImportJobUploadCSV tests.


# ---------------------------------------------------------------------------
# Import Job Lifecycle Tests
# ---------------------------------------------------------------------------


class TestImportJobLifecycle(BaseImportJobAPITest):
    def test_is_marked_failed_if_required_columns_missing(self, editor_client, csv_invalid_columns):
        resp = editor_client.post(
            self.endpoint,
            data=csv_invalid_columns.read(),
            content_type="text/csv",
        )
        data = resp.json()
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {data}"

        latest_job = ImportJob.objects.order_by("-created_at").first()
        assert latest_job is not None, "No ImportJob was created"
        assert latest_job.status == ImportJob.Status.FAILED, (
            f"Expected status FAILED, got {latest_job.status}"
        )
