from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PhotoViewSet

router = DefaultRouter(
    trailing_slash=False
)  # remove the need for trailing slashes is my preference
router.register(r"photos", PhotoViewSet, basename="photos")


urlpatterns = [
    path("", include(router.urls)),
]

urlpatterns += router.urls
