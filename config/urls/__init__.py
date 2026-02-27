"""
This is the root URL configuration for the project.
"""

from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView

urlpatterns = [
    path("admin/", admin.site.urls),
    # API
    path("api/v1/", include("config.urls.api_v1")),
    # OpenAPI schema (machine-readable)
    re_path(r"^api/schema/?$", SpectacularAPIView.as_view(), name="schema"),
    # Interactive docs
    re_path(
        r"^api/(re|api-?)?docs?/?$", SpectacularRedocView.as_view(url_name="schema"), name="redoc"
    ),
]
