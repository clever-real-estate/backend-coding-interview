"""Unit tests for routes/photos.py — no database required."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from routes.photos import Photo, PhotoSrc, _row_to_photo

# ── Fixtures ──────────────────────────────────────────────────────────────────

NOW = datetime(2024, 6, 1, 12, 0, 0, tzinfo=timezone.utc)

BASE_SRC = {
    "original":  "https://example.com/original.jpg",
    "large2x":   "https://example.com/large2x.jpg",
    "large":     "https://example.com/large.jpg",
    "medium":    "https://example.com/medium.jpg",
    "small":     "https://example.com/small.jpg",
    "portrait":  "https://example.com/portrait.jpg",
    "landscape": "https://example.com/landscape.jpg",
    "tiny":      "https://example.com/tiny.jpg",
}


def make_row(**overrides) -> dict:
    row = {
        "id":               21751820,
        "width":            3888,
        "height":           5184,
        "url":              "https://www.pexels.com/photo/21751820/",
        "photographer":     "Felix",
        "photographer_url": "https://www.pexels.com/@felix-57767809",
        "photographer_id":  57767809,
        "avg_color":        "#333831",
        "src":              BASE_SRC.copy(),
        "alt":              "A small island surrounded by trees in the middle of a lake",
        "created_at":       NOW,
        "updated_at":       NOW,
    }
    row.update(overrides)
    return row


# ── _row_to_photo ─────────────────────────────────────────────────────────────

def test_row_to_photo_returns_photo_instance():
    assert isinstance(_row_to_photo(make_row()), Photo)


def test_row_to_photo_scalar_fields():
    photo = _row_to_photo(make_row())
    assert photo.id == 21751820
    assert photo.width == 3888
    assert photo.height == 5184
    assert photo.photographer == "Felix"
    assert photo.photographer_id == 57767809
    assert photo.avg_color == "#333831"
    assert photo.alt == "A small island surrounded by trees in the middle of a lake"


def test_row_to_photo_src_is_photo_src_instance():
    photo = _row_to_photo(make_row())
    assert isinstance(photo.src, PhotoSrc)


def test_row_to_photo_src_fields():
    photo = _row_to_photo(make_row())
    assert photo.src.original == "https://example.com/original.jpg"
    assert photo.src.large2x  == "https://example.com/large2x.jpg"
    assert photo.src.tiny     == "https://example.com/tiny.jpg"


def test_row_to_photo_nullable_avg_color():
    photo = _row_to_photo(make_row(avg_color=None))
    assert photo.avg_color is None


def test_row_to_photo_timestamps_preserved():
    photo = _row_to_photo(make_row())
    assert photo.created_at == NOW
    assert photo.updated_at == NOW


# ── PhotoSrc model validation ─────────────────────────────────────────────────

def test_photo_src_requires_all_fields():
    with pytest.raises(ValidationError):
        PhotoSrc(original="x")      # missing 7 fields


def test_photo_src_all_fields_accepted():
    src = PhotoSrc(**BASE_SRC)
    assert src.original == BASE_SRC["original"]
    assert src.landscape == BASE_SRC["landscape"]


# ── Photo model validation ────────────────────────────────────────────────────

def test_photo_model_serialises_to_dict():
    photo = _row_to_photo(make_row())
    d = photo.model_dump()
    assert d["id"] == 21751820
    assert isinstance(d["src"], dict)
    assert "original" in d["src"]
