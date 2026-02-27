from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler


def _flatten_errors(detail, attr=None):
    """Recursively flatten DRF error detail into standardized {code, detail, attr} items."""
    errors = []
    if isinstance(detail, list):
        for item in detail:
            if hasattr(item, "code"):
                errors.append({"code": item.code, "detail": str(item), "attr": attr})
            else:
                errors.extend(_flatten_errors(item, attr))
    elif isinstance(detail, dict):
        for key, value in detail.items():
            # "non_field_errors" and "detail" are non-field DRF sentinel keys
            next_attr = None if key in ("non_field_errors", "detail") else key
            errors.extend(_flatten_errors(value, next_attr))
    elif hasattr(detail, "code"):
        errors.append({"code": detail.code, "detail": str(detail), "attr": attr})
    else:
        errors.append({"code": "invalid", "detail": str(detail), "attr": attr})
    return errors


def custom_exception_handler(exc, context):
    """
    Wraps DRF's default exception handler to produce a consistent error envelope:

        {
            "type": "<error_type>",
            "errors": [
                {"code": "<code>", "detail": "<message>", "attr": "<field_or_null>"},
                ...
            ]
        }

    Registered via REST_FRAMEWORK["EXCEPTION_HANDLER"] in settings.
    """
    if isinstance(exc, IntegrityError):
        return Response(
            {
                "type": "validation_error",
                "errors": [
                    {
                        "code": "unique",
                        "detail": "A record with this data already exists.",
                        "attr": None,
                    }
                ],
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, ValidationError):
        error_type = "validation_error"
        errors = _flatten_errors(response.data)
    else:
        error_type = getattr(exc, "default_code", "error")
        detail = response.data.get("detail", "")
        code = getattr(detail, "code", error_type)
        errors = [{"code": code, "detail": str(detail), "attr": None}]

    response.data = {"type": error_type, "errors": errors}
    return response
