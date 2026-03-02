"""
Smoke tests — run against the live Docker stack.

Default target: http://localhost:8000
Override:       API_BASE_URL=http://api:8000 pytest tests/smoke/
"""

import requests

from tests.conftest import AUTH_HEADERS, BASE_URL, TIMEOUT

# ── Auth ──────────────────────────────────────────────────────────────────────

def test_missing_api_key_returns_422():
    r = requests.get(f"{BASE_URL}/photos", timeout=TIMEOUT)
    assert r.status_code == 422


def test_invalid_api_key_returns_401():
    r = requests.get(f"{BASE_URL}/photos", headers={"x-api-key": "wrong_key"}, timeout=TIMEOUT)
    assert r.status_code == 401


# ── GET /photos — basic ───────────────────────────────────────────────────────

def test_list_photos_returns_200():
    r = requests.get(f"{BASE_URL}/photos", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200


def test_list_photos_returns_list():
    r = requests.get(f"{BASE_URL}/photos", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert isinstance(r.json(), list)


def test_list_photos_contains_data():
    r = requests.get(f"{BASE_URL}/photos", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert len(r.json()) > 0


def test_photo_has_required_fields():
    r = requests.get(f"{BASE_URL}/photos?limit=1", headers=AUTH_HEADERS, timeout=TIMEOUT)
    photo = r.json()[0]
    for field in ("id", "width", "height", "url", "photographer",
                  "photographer_url", "photographer_id", "avg_color",
                  "src", "alt", "created_at", "updated_at"):
        assert field in photo, f"Missing field: {field}"


def test_src_has_all_size_variants():
    r = requests.get(f"{BASE_URL}/photos?limit=1", headers=AUTH_HEADERS, timeout=TIMEOUT)
    src = r.json()[0]["src"]
    for key in ("original", "large2x", "large", "medium",
                "small", "portrait", "landscape", "tiny"):
        assert key in src, f"Missing src key: {key}"


# ── GET /photos — filters ─────────────────────────────────────────────────────

def test_filter_by_id_returns_single_photo():
    r = requests.get(f"{BASE_URL}/photos?id=21751820", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) == 1
    assert photos[0]["id"] == 21751820


def test_filter_by_nonexistent_id_returns_empty():
    r = requests.get(f"{BASE_URL}/photos?id=9999999999", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert r.json() == []


def test_filter_by_photographer_id():
    r = requests.get(f"{BASE_URL}/photos?photographer_id=57767809", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) > 0
    assert all(p["photographer_id"] == 57767809 for p in photos)


def test_filter_by_photographer_exact_match():
    # photographer filter is an exact, case-insensitive match via photographer_normalized
    r = requests.get(f"{BASE_URL}/photos?photographer=Felix", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) > 0
    assert all(p["photographer"].lower() == "felix" for p in photos)


def test_filter_by_photographer_case_insensitive():
    r_orig  = requests.get(f"{BASE_URL}/photos?photographer=Felix", headers=AUTH_HEADERS, timeout=TIMEOUT)
    r_lower = requests.get(f"{BASE_URL}/photos?photographer=felix", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r_orig.json() == r_lower.json()


def test_filter_by_photographer_partial_does_not_match():
    # /photos uses exact matching; partial names belong in /photos/search
    r = requests.get(f"{BASE_URL}/photos?photographer=fel", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert r.json() == []


def test_filter_after_created_at_returns_results():
    r = requests.get(
        f"{BASE_URL}/photos?after_created_at=2020-01-01T00:00:00Z",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_filter_before_created_at_in_past_returns_empty():
    r = requests.get(
        f"{BASE_URL}/photos?before_created_at=2000-01-01T00:00:00Z",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    assert r.json() == []


def test_combined_filters():
    r = requests.get(
        f"{BASE_URL}/photos?photographer_id=57767809&after_created_at=2020-01-01T00:00:00Z",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    photos = r.json()
    assert all(p["photographer_id"] == 57767809 for p in photos)


# ── GET /photos — pagination ──────────────────────────────────────────────────

def test_pagination_no_overlap():
    r1 = requests.get(f"{BASE_URL}/photos?limit=5&offset=0", headers=AUTH_HEADERS, timeout=TIMEOUT)
    r2 = requests.get(f"{BASE_URL}/photos?limit=5&offset=5", headers=AUTH_HEADERS, timeout=TIMEOUT)
    ids1 = {p["id"] for p in r1.json()}
    ids2 = {p["id"] for p in r2.json()}
    assert ids1.isdisjoint(ids2)


def test_limit_too_low_returns_422():
    r = requests.get(f"{BASE_URL}/photos?limit=0", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


def test_limit_too_high_returns_422():
    r = requests.get(f"{BASE_URL}/photos?limit=1001", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


def test_negative_offset_returns_422():
    r = requests.get(f"{BASE_URL}/photos?offset=-1", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


# ── GET /photos/search ────────────────────────────────────────────────────────

def test_search_no_params_returns_422():
    r = requests.get(f"{BASE_URL}/photos/search", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


def test_search_by_alt_partial():
    r = requests.get(f"{BASE_URL}/photos/search?alt=lake", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) > 0
    assert all("lake" in p["alt"].lower() for p in photos)


def test_search_by_alt_case_insensitive():
    r_lower = requests.get(f"{BASE_URL}/photos/search?alt=lake", headers=AUTH_HEADERS, timeout=TIMEOUT)
    r_upper = requests.get(f"{BASE_URL}/photos/search?alt=LAKE", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r_lower.json() == r_upper.json()


def test_search_by_photographer_partial():
    r = requests.get(f"{BASE_URL}/photos/search?photographer=fel", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) > 0
    assert all("fel" in p["photographer"].lower() for p in photos)


def test_search_by_photographer_case_insensitive():
    r_lower = requests.get(f"{BASE_URL}/photos/search?photographer=felix", headers=AUTH_HEADERS, timeout=TIMEOUT)
    r_upper = requests.get(f"{BASE_URL}/photos/search?photographer=FELIX", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r_lower.json() == r_upper.json()


def test_search_both_params_combined_with_and():
    # Both filters must match — Felix + lake should return Felix's lake photo
    r = requests.get(
        f"{BASE_URL}/photos/search?photographer=felix&alt=lake",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    photos = r.json()
    assert len(photos) > 0
    assert all(
        "felix" in p["photographer"].lower() and "lake" in p["alt"].lower()
        for p in photos
    )


def test_search_no_match_returns_empty_list():
    r = requests.get(
        f"{BASE_URL}/photos/search?alt=xyzzy_no_match_12345",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    assert r.json() == []


def test_search_pagination():
    r1 = requests.get(f"{BASE_URL}/photos/search?alt=a&limit=3&offset=0", headers=AUTH_HEADERS, timeout=TIMEOUT)
    r2 = requests.get(f"{BASE_URL}/photos/search?alt=a&limit=3&offset=3", headers=AUTH_HEADERS, timeout=TIMEOUT)
    ids1 = {p["id"] for p in r1.json()}
    ids2 = {p["id"] for p in r2.json()}
    assert ids1.isdisjoint(ids2)


# ── GET /photos/{id} ─────────────────────────────────────────────────────────

def test_get_photo_by_id_returns_single_object():
    r = requests.get(f"{BASE_URL}/photos/21751820", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    photo = r.json()
    assert isinstance(photo, dict)
    assert photo["id"] == 21751820


def test_get_photo_by_id_not_found_returns_404():
    r = requests.get(f"{BASE_URL}/photos/9999999999", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 404


def test_get_photo_by_id_requires_auth():
    r = requests.get(f"{BASE_URL}/photos/21751820", timeout=TIMEOUT)
    assert r.status_code == 422


# ── Sorting — GET /photos ─────────────────────────────────────────────────────

def _is_sorted(values, reverse=False) -> bool:
    """Check that a list is monotonically non-decreasing (or non-increasing)."""
    pairs = zip(values, values[1:])
    return all(a >= b for a, b in pairs) if reverse else all(a <= b for a, b in pairs)


def test_sort_by_id_asc():
    r = requests.get(f"{BASE_URL}/photos?sort_by=id&sort_order=asc", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert _is_sorted([p["id"] for p in r.json()])


def test_sort_by_id_desc():
    r = requests.get(f"{BASE_URL}/photos?sort_by=id&sort_order=desc", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert _is_sorted([p["id"] for p in r.json()], reverse=True)


def test_sort_by_photographer_id_asc():
    r = requests.get(f"{BASE_URL}/photos?sort_by=photographer_id&sort_order=asc", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert _is_sorted([p["photographer_id"] for p in r.json()])


def test_sort_by_created_at_desc():
    r = requests.get(f"{BASE_URL}/photos?sort_by=created_at&sort_order=desc", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert _is_sorted([p["created_at"] for p in r.json()], reverse=True)


def test_sort_by_updated_at_asc():
    r = requests.get(f"{BASE_URL}/photos?sort_by=updated_at&sort_order=asc", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 200
    assert _is_sorted([p["updated_at"] for p in r.json()])


def test_invalid_sort_by_returns_422():
    r = requests.get(f"{BASE_URL}/photos?sort_by=alt", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


def test_invalid_sort_order_returns_422():
    r = requests.get(f"{BASE_URL}/photos?sort_order=random", headers=AUTH_HEADERS, timeout=TIMEOUT)
    assert r.status_code == 422


# ── Sorting — GET /photos/search ─────────────────────────────────────────────

def test_search_sort_by_photographer_id_desc():
    r = requests.get(
        f"{BASE_URL}/photos/search?alt=a&sort_by=photographer_id&sort_order=desc",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    assert _is_sorted([p["photographer_id"] for p in r.json()], reverse=True)


def test_search_sort_by_created_at_asc():
    r = requests.get(
        f"{BASE_URL}/photos/search?alt=a&sort_by=created_at&sort_order=asc",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 200
    assert _is_sorted([p["created_at"] for p in r.json()])


def test_search_invalid_sort_by_returns_422():
    r = requests.get(
        f"{BASE_URL}/photos/search?alt=a&sort_by=url",
        headers=AUTH_HEADERS,
        timeout=TIMEOUT,
    )
    assert r.status_code == 422
