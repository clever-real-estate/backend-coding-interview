"""
API v1 URL Configuration
"""

# This doesn't live inside apps/photos/urls.py to allow adding other non-photos domains to the API in the future (e.g. user management).

from django.urls import include, path, re_path
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from apps.photos import views

router = DefaultRouter(use_regex_path=True)
# We have to manually set the trailing slash to be optional because DRF's DefaultRouter doesn't support this out of the box.
# We want to allow both /api/v1/photos and /api/v1/photos/ to work.
router.trailing_slash = "/?"
router.register("photos", views.PhotoViewSet, basename="photo")
router.register("photographers", views.PhotographerViewSet, basename="photographer")
router.register("import-jobs", views.ImportJobViewSet, basename="import-job")

nested_photo_variants_router = NestedDefaultRouter(router, "photos", lookup="photo")
nested_photo_variants_router.register("variants", views.PhotoVariantViewSet, basename="photo-variants")

nested_import_jobs_router = NestedDefaultRouter(router, "import-jobs", lookup="import_job")
nested_import_jobs_router.register("errors", views.ImportJobErrorViewSet, basename="import-job-errors")
nested_import_jobs_router.register("photos", views.ImportJobPhotoViewSet, basename="import-job-photos")


auth_paths = [
    re_path(r"^token/refresh/?$", TokenRefreshView.as_view(), name="token_refresh"),
    re_path(r"^token/?$", TokenObtainPairView.as_view(), name="token_obtain_pair"),
]

# These will all be prefixed with /api/v1/
urlpatterns = [
    # Base routes (photos, photographers)
    path("", include(router.urls)),

    # Nested routes (photos/{id}/variants, import-jobs/{id}/errors|photos)
    path("", include(nested_photo_variants_router.urls)),
    path("", include(nested_import_jobs_router.urls)),
    path("auth/", include(auth_paths)),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
]
