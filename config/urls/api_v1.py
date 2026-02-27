"""
API v1 URL configuration.

This module defines the public API surface for v1, including:
  - Resource routes (photos, photographers, import jobs)
  - Nested routes
  - Authentication endpoints (JWT)
"""

from django.urls import include, path, re_path
from drf_spectacular.utils import extend_schema
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from apps.photos import views
from config.open_api_docs.examples import (
    OBTAIN_TOKEN_REQUEST,
    OBTAIN_TOKEN_RESPONSE,
    REFRESH_TOKEN_REQUEST,
    REFRESH_TOKEN_RESPONSE,
)
from config.throttling import ObtainTokenThrottle, RefreshTokenThrottle

# =============================================================================
# Authentication (JWT)
# =============================================================================
# We subclass SimpleJWT's views to:
#   - Assign consistent OpenAPI tags
#   - Provide stable operation_ids
#   - Attach example payloads
#
# We decorate the `post` method instead of the class to avoid
# drf-spectacular warnings on APIView subclasses.


class ObtainTokenView(TokenObtainPairView):
    # Keyed on the submitted username so each account gets its own bucket.
    # Rate is configured via THROTTLE_OBTAIN_TOKEN env var (default: 5/min).
    throttle_classes = [ObtainTokenThrottle]

    @extend_schema(
        tags=["auth"],
        operation_id="obtain_token",
        examples=[OBTAIN_TOKEN_REQUEST, OBTAIN_TOKEN_RESPONSE],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class RefreshTokenView(TokenRefreshView):
    # Keyed on user_id decoded from the submitted refresh JWT (falls back to IP).
    # Rate is configured via THROTTLE_REFRESH_TOKEN env var (default: 5/min).
    throttle_classes = [RefreshTokenThrottle]

    @extend_schema(
        tags=["auth"],
        operation_id="refresh_token",
        examples=[REFRESH_TOKEN_REQUEST, REFRESH_TOKEN_RESPONSE],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


# =============================================================================
# Primary Routers
# =============================================================================

router = DefaultRouter(use_regex_path=True)

# Allow both `/endpoint` and `/endpoint/`
router.trailing_slash = "/?"

router.register("photos", views.PhotoViewSet, basename="photo")
router.register("photographers", views.PhotographerViewSet, basename="photographer")
router.register("import-jobs", views.ImportJobViewSet, basename="import-job")


# =============================================================================
# Nested Routers
# =============================================================================

# /photos/{photo_id}/variants/
nested_photo_variants_router = NestedDefaultRouter(router, "photos", lookup="photo")
nested_photo_variants_router.register(
    "variants", views.PhotoVariantViewSet, basename="photo-variants"
)

# /import-jobs/{import_job_id}/errors/
# /import-jobs/{import_job_id}/photos/
nested_import_jobs_router = NestedDefaultRouter(router, "import-jobs", lookup="import_job")
nested_import_jobs_router.register(
    "errors", views.ImportJobErrorViewSet, basename="import-job-errors"
)
nested_import_jobs_router.register(
    "photos", views.ImportJobPhotoViewSet, basename="import-job-photos"
)


# =============================================================================
# Auth Routes
# =============================================================================

auth_paths = [
    re_path(r"^token/refresh/?$", RefreshTokenView.as_view(), name="token_refresh"),
    re_path(r"^token/?$", ObtainTokenView.as_view(), name="token_obtain_pair"),
]


# =============================================================================
# URL Patterns
# =============================================================================
# All routes are prefixed upstream with `/api/v1/`.

urlpatterns = [
    # Core resources
    path("", include(router.urls)),
    # Nested resources
    path("", include(nested_photo_variants_router.urls)),
    path("", include(nested_import_jobs_router.urls)),
    # Authentication
    path("auth/", include(auth_paths)),
]
