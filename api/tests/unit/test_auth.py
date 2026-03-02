"""Unit tests for auth.py — no database required."""

from auth import hash_api_key


def test_hash_is_deterministic():
    assert hash_api_key("clever_apikey") == hash_api_key("clever_apikey")


def test_different_keys_produce_different_hashes():
    assert hash_api_key("key_a") != hash_api_key("key_b")


def test_hash_is_hex_string_of_64_chars():
    result = hash_api_key("anything")
    assert len(result) == 64
    assert all(c in "0123456789abcdef" for c in result)


def test_hash_is_case_sensitive():
    # API keys are case-sensitive; the hash must reflect that.
    assert hash_api_key("MyKey") != hash_api_key("mykey")


def test_empty_string_hashes_consistently():
    # Edge case: empty key should still produce a stable hash.
    h = hash_api_key("")
    assert isinstance(h, str)
    assert len(h) == 64
