from unittest.mock import MagicMock, patch

import pytest
from django.db import OperationalError
from redis.exceptions import RedisError

pytestmark = pytest.mark.django_db


def _mock_redis():
    """Return a patch context that makes Redis respond normally."""
    return patch("config.health.get_redis_connection", return_value=MagicMock())


class TestHealth:
    def test_ok(self, client):
        with _mock_redis():
            response = client.get("/health/")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "db": "ok", "cache": "ok"}

    def test_db_down(self, client):
        with _mock_redis(), patch("config.health.connection") as mock_db:
            mock_db.cursor.side_effect = OperationalError("connection refused")
            response = client.get("/health/")

        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "error"
        assert "connection refused" in data["db"]
        assert data["cache"] == "ok"

    def test_cache_down(self, client):
        with patch("config.health.get_redis_connection") as mock_redis:
            mock_redis.return_value.ping.side_effect = RedisError("connection refused")
            response = client.get("/health/")

        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "error"
        assert data["db"] == "ok"
        assert "connection refused" in data["cache"]

    def test_both_down(self, client):
        with (
            patch("config.health.connection") as mock_db,
            patch("config.health.get_redis_connection") as mock_redis,
        ):
            mock_db.cursor.side_effect = OperationalError("db gone")
            mock_redis.return_value.ping.side_effect = RedisError("cache gone")
            response = client.get("/health/")

        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "error"
        assert "db gone" in data["db"]
        assert "cache gone" in data["cache"]
