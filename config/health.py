import json

from django.db import OperationalError, connection
from django.http import HttpRequest, HttpResponse
from django_redis import get_redis_connection
from redis.exceptions import RedisError


def health(_request: HttpRequest) -> HttpResponse:
    errors: dict[str, str] = {}

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except OperationalError as exc:
        errors["db"] = str(exc)

    try:
        get_redis_connection("default").ping()
    except RedisError as exc:
        errors["cache"] = str(exc)

    if errors:
        body = {
            "status": "error",
            **{k: "ok" for k in ("db", "cache") if k not in errors},
            **errors,
        }
        return HttpResponse(json.dumps(body), content_type="application/json", status=503)

    return HttpResponse(
        json.dumps({"status": "ok", "db": "ok", "cache": "ok"}),
        content_type="application/json",
    )
