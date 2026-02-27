from drf_spectacular.utils import OpenApiExample

# ---------------------------------------------------------------------------
# JWT tokens (shared across auth examples)
# ---------------------------------------------------------------------------

VALID_ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzcyMTczNzc2LCJpYXQiOjE3NzIxNzM0NzYsImp0aSI6IjY2MjgwMjFjMDhmNTRkMzliMDgzNzgyZjM1OGExYWFkIiwidXNlcl9pZCI6IjEifQ.Q0yY5cEl9vT2EYkTlYAmD-pt4m5sCLRQ_02QZg9FaP4"
VALID_REFRESH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc3MjI1OTg3NiwiaWF0IjoxNzcyMTczNDc2LCJqdGkiOiIwYzQ1YzQ3Y2ZmMDk0ZGE4YmQ4MGFlMTg0OTFkYWFhMyIsInVzZXJfaWQiOiIxIn0.UExP6Napa89yz22_7bBdirUrcIBSbqKYdYwpu6u7Yak"

# ---------------------------------------------------------------------------
# Raw data (private – referenced by OpenApiExample instances below)
# ---------------------------------------------------------------------------

_PHOTOGRAPHER = {
    "id": 1,
    "external_id": 770487,
    "name": "Patrick Sanchez",
    "profile_url": "https://www.pexels.com/u/patricksanchez",
}

_PHOTO_EXTERNAL_ID = 3341057
_PHOTO_BASE_URL = (
    f"https://images.pexels.com/photos/{_PHOTO_EXTERNAL_ID}/pexels-photo-{_PHOTO_EXTERNAL_ID}.jpeg"
)

_VARIANTS = [
    {"id": 1, "variant_type": "original", "image_url": _PHOTO_BASE_URL},
    {
        "id": 2,
        "variant_type": "large",
        "image_url": f"{_PHOTO_BASE_URL}?auto=compress&cs=tinysrgb&h=650&w=940",
    },
    {
        "id": 3,
        "variant_type": "small",
        "image_url": f"{_PHOTO_BASE_URL}?auto=compress&cs=tinysrgb&h=350",
    },
]
_VARIANT = _VARIANTS[0]

_PHOTO = {
    "id": 1,
    "external_id": _PHOTO_EXTERNAL_ID,
    "original_width": 5184,
    "original_height": 3456,
    "source_page_url": f"https://www.pexels.com/photo/{_PHOTO_EXTERNAL_ID}",
    "avg_color": "#bc8961",
    "alt": "Sunset over rolling hills at golden hour",
    "photographer": _PHOTOGRAPHER,
    "import_job": None,
    "original_aspect_ratio": 1.5,
    "variants": _VARIANTS,
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z",
}


_IMPORT_JOB = {
    "id": 7,
    "status": "complete",
    "total_rows": 150,
    "processed_rows": 148,
    "error_count": 2,
    "started_at": "2024-01-15T10:00:00Z",
    "completed_at": "2024-01-15T10:00:45Z",
    "created_at": "2024-01-15T10:00:00Z",
}

_IMPORT_JOB_ERROR = {
    "id": 1,
    "csv_row_number": 42,
    "external_id": "99999",
    "error_message": "UNIQUE constraint failed: photos_photo.external_id",
    "created_at": "2024-01-15T10:00:12Z",
}

# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

OBTAIN_TOKEN_REQUEST = OpenApiExample(
    "Login",
    value={"username": "editor", "password": "your-password"},
    request_only=True,
)
OBTAIN_TOKEN_RESPONSE = OpenApiExample(
    "Token pair",
    value={"access": VALID_ACCESS_TOKEN, "refresh": VALID_REFRESH_TOKEN},
    response_only=True,
    status_codes=["200"],
)
REFRESH_TOKEN_REQUEST = OpenApiExample(
    "Refresh access token",
    value={"refresh": VALID_REFRESH_TOKEN},
    request_only=True,
)
REFRESH_TOKEN_RESPONSE = OpenApiExample(
    "New access token",
    value={"access": VALID_ACCESS_TOKEN},
    response_only=True,
    status_codes=["200"],
)

# ---------------------------------------------------------------------------
# Photos
# ---------------------------------------------------------------------------

_PHOTO_WRITE_VALUE = {
    "external_id": _PHOTO_EXTERNAL_ID,
    "original_width": _PHOTO["original_width"],
    "original_height": _PHOTO["original_height"],
    "source_page_url": _PHOTO["source_page_url"],
    "avg_color": _PHOTO["avg_color"],
    "alt": _PHOTO["alt"],
    "photographer_id": 1,
}

LIST_PHOTOS = OpenApiExample(
    "Paginated photo list",
    value=_PHOTO,
    response_only=True,
    status_codes=["200"],
)
RETRIEVE_PHOTO = OpenApiExample(
    "Photo detail",
    value=_PHOTO,
    response_only=True,
    status_codes=["200"],
)
CREATE_PHOTO_REQUEST = OpenApiExample(
    "Create photo",
    value=_PHOTO_WRITE_VALUE,
    request_only=True,
)
CREATE_PHOTO_RESPONSE = OpenApiExample(
    "Created photo",
    value=_PHOTO,
    response_only=True,
    status_codes=["201"],
)
UPDATE_PHOTO_REQUEST = OpenApiExample(
    "Update photo",
    value=_PHOTO_WRITE_VALUE,
    request_only=True,
)
UPDATE_PHOTO_RESPONSE = OpenApiExample(
    "Updated photo",
    value=_PHOTO,
    response_only=True,
    status_codes=["200"],
)
PARTIAL_UPDATE_PHOTO_REQUEST = OpenApiExample(
    "Partially update photo",
    value={"alt": _PHOTO["alt"]},
    request_only=True,
)
PARTIAL_UPDATE_PHOTO_RESPONSE = OpenApiExample(
    "Patched photo",
    value=_PHOTO,
    response_only=True,
    status_codes=["200"],
)

# ---------------------------------------------------------------------------
# Photographers
# ---------------------------------------------------------------------------

_PHOTOGRAPHER_WRITE_VALUE = {
    "external_id": _PHOTOGRAPHER["external_id"],
    "name": _PHOTOGRAPHER["name"],
    "profile_url": _PHOTOGRAPHER["profile_url"],
}

LIST_PHOTOGRAPHERS = OpenApiExample(
    "Paginated photographer list",
    value=_PHOTOGRAPHER,
    response_only=True,
    status_codes=["200"],
)
RETRIEVE_PHOTOGRAPHER = OpenApiExample(
    "Photographer detail",
    value=_PHOTOGRAPHER,
    response_only=True,
    status_codes=["200"],
)
CREATE_PHOTOGRAPHER_REQUEST = OpenApiExample(
    "Create photographer",
    value=_PHOTOGRAPHER_WRITE_VALUE,
    request_only=True,
)
CREATE_PHOTOGRAPHER_RESPONSE = OpenApiExample(
    "Created photographer",
    value=_PHOTOGRAPHER,
    response_only=True,
    status_codes=["201"],
)
UPDATE_PHOTOGRAPHER_REQUEST = OpenApiExample(
    "Update photographer",
    value=_PHOTOGRAPHER_WRITE_VALUE,
    request_only=True,
)
UPDATE_PHOTOGRAPHER_RESPONSE = OpenApiExample(
    "Updated photographer",
    value=_PHOTOGRAPHER,
    response_only=True,
    status_codes=["200"],
)
PARTIAL_UPDATE_PHOTOGRAPHER_REQUEST = OpenApiExample(
    "Partially update photographer",
    value={"name": _PHOTOGRAPHER["name"]},
    request_only=True,
)
PARTIAL_UPDATE_PHOTOGRAPHER_RESPONSE = OpenApiExample(
    "Patched photographer",
    value=_PHOTOGRAPHER,
    response_only=True,
    status_codes=["200"],
)

# ---------------------------------------------------------------------------
# Photo Variants
# ---------------------------------------------------------------------------

_PHOTO_VARIANT_WRITE_VALUE = {
    "variant_type": "large",
    "image_url": _VARIANTS[1]["image_url"],
}

LIST_PHOTO_VARIANTS = OpenApiExample(
    "Variant list",
    value=_VARIANT,
    response_only=True,
    status_codes=["200"],
)
RETRIEVE_PHOTO_VARIANT = OpenApiExample(
    "Variant detail",
    value=_VARIANT,
    response_only=True,
    status_codes=["200"],
)
CREATE_PHOTO_VARIANT_REQUEST = OpenApiExample(
    "Create variant",
    value=_PHOTO_VARIANT_WRITE_VALUE,
    request_only=True,
)
CREATE_PHOTO_VARIANT_RESPONSE = OpenApiExample(
    "Created variant",
    value=_VARIANT,
    response_only=True,
    status_codes=["201"],
)
UPDATE_PHOTO_VARIANT_REQUEST = OpenApiExample(
    "Update variant",
    value=_PHOTO_VARIANT_WRITE_VALUE,
    request_only=True,
)
UPDATE_PHOTO_VARIANT_RESPONSE = OpenApiExample(
    "Updated variant",
    value=_VARIANT,
    response_only=True,
    status_codes=["200"],
)
PARTIAL_UPDATE_PHOTO_VARIANT_REQUEST = OpenApiExample(
    "Partially update variant",
    value={"image_url": _VARIANT["image_url"]},
    request_only=True,
)
PARTIAL_UPDATE_PHOTO_VARIANT_RESPONSE = OpenApiExample(
    "Patched variant",
    value=_VARIANT,
    response_only=True,
    status_codes=["200"],
)

# ---------------------------------------------------------------------------
# Import Jobs
# ---------------------------------------------------------------------------

LIST_IMPORT_JOBS = OpenApiExample(
    "Paginated import job list",
    value=_IMPORT_JOB,
    response_only=True,
    status_codes=["200"],
)
RETRIEVE_IMPORT_JOB = OpenApiExample(
    "Import job detail",
    value=_IMPORT_JOB,
    response_only=True,
    status_codes=["200"],
)
CREATE_IMPORT_JOB_RESPONSE = OpenApiExample(
    "Completed job (with errors)",
    value=_IMPORT_JOB,
    response_only=True,
    status_codes=["201"],
)
LIST_IMPORT_JOB_ERRORS = OpenApiExample(
    "Paginated error list",
    value=_IMPORT_JOB_ERROR,
    response_only=True,
    status_codes=["200"],
)
LIST_IMPORT_JOB_PHOTOS = OpenApiExample(
    "Photos from an import job",
    value=_PHOTO,
    response_only=True,
    status_codes=["200"],
)
CREATE_IMPORT_JOB_CURL_MD = """
```bash
curl -X POST   -H "Authorization: Bearer $access"   -H "Content-Type: text/csv" \
--data-binary @photos.csv   http://localhost:8000/api/v1/import-jobs
```
"""
