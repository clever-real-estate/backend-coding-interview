from django.urls import include, path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

auth_paths = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]

# These will all be prefixed with /api/v1/
urlpatterns = [
    path("auth/", include(auth_paths)),
    path("photos/", include("apps.photos.urls")),
]
