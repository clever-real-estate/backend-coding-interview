from pathlib import Path

import pytest
from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from apps.photos.permissions import Roles


# ========================================================
# File Fixtures
# ========================================================


@pytest.fixture
def file_factory():
    data_dir = Path(__file__).parent / "data"

    def _make(name: str, content_type="text/csv") -> SimpleUploadedFile:
        file_path = data_dir / name
        content = file_path.read_bytes()

        file = SimpleUploadedFile(
            name=name,
            content=content,
            content_type=content_type,
        )
        return file

    return _make


@pytest.fixture
def valid_csv(file_factory):
    return file_factory("import_valid.csv")


@pytest.fixture
def csv_with_row_errors(file_factory):
    return file_factory("import_some_row_errors.csv")


@pytest.fixture
def csv_invalid_columns(file_factory):
    return file_factory("import_invalid_columns.csv")


@pytest.fixture
def empty_csv(file_factory):
    return file_factory("empty_file.csv")


@pytest.fixture
def empty_xlsx_file(file_factory):
    return file_factory(
        "empty_excel_sheet.xlsx",
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


# =======================================================
# API Client Fixtures
# =======================================================


@pytest.fixture
def unauthenticated_client():
    """Fixture that returns an unauthenticated APIClient."""
    return APIClient()


@pytest.fixture
def authenticated_client():
    """Fixture that returns an authenticated APIClient with a test user."""
    user = User.objects.create_user(username="testuser", password="testpass123", id=1)
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def editor_client():
    """This fixture provides a client authenticated as a user with EDITOR permissions."""
    editor_group, _ = Group.objects.get_or_create(name=Roles.EDITOR)
    user = User.objects.create_user(username="editor", password="testpass123")
    user.groups.add(editor_group)
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def user_client():
    """This fixture provides a client authenticated as a user with USER permissions."""
    user_group, _ = Group.objects.get_or_create(name=Roles.USER)
    user = User.objects.create_user(username="reader", password="testpass123")
    user.groups.add(user_group)
    client = APIClient()
    client.force_authenticate(user=user)
    return client


# =======================================================
# Base Test Classes
# =======================================================


class BaseAPITest:
    endpoint = None

    def _get(self, client, query: str = ""):
        """Does a GET request to {endpoint}{query} and returns the response."""
        return client.get(f"{self.endpoint}{query}")

    def _results(self, response):
        assert response.status_code == 200
        return response.json().get("results", [])
