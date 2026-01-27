from django.urls import include, path
from rest_framework import routers

from photos import views

router = routers.DefaultRouter()
router.register(r"photos", views.PhotoViewSet)
router.register(r"photographers", views.PhotographerViewSet)

# Wire up our API using automatic URL routing.
# Additionally, we include login URLs for the browsable API.
urlpatterns = [
    path("", include(router.urls)),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
]

