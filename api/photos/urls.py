from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PhotographerViewSet, PhotoViewSet

router = DefaultRouter(
    trailing_slash=False
)  # remove the need for trailing slashes is my preference
router.register(r"photos", PhotoViewSet, basename="photos")
router.register(r"photographers", PhotographerViewSet, basename="photographer")

urlpatterns = router.urls
