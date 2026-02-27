"""
This is the root URL configuration for the project.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView

from config.health import health


def handler404(request, exception=None):
    return JsonResponse(
        {
            "type": "not_found",
            "errors": [{"code": "not_found", "detail": "Not found.", "attr": None}],
        },
        status=404,
    )


def handler500(request):
    return JsonResponse(
        {
            "type": "error",
            "errors": [{"code": "error", "detail": "A server error occurred.", "attr": None}],
        },
        status=500,
    )


urlpatterns = [
    re_path(r"^admin/?", admin.site.urls),
    # API
    re_path(r"^api/v1/?", include("config.urls.api_v1")),
    # OpenAPI schema (machine-readable)
    re_path(r"^api/schema/?$", SpectacularAPIView.as_view(), name="schema"),
    # Interactive docs
    re_path(
        r"^api/(re|api-?)?docs?/?$", SpectacularRedocView.as_view(url_name="schema"), name="redoc"
    ),
    re_path(r"^health/?$", health, name="health"),
]
