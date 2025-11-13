from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from django_restql.mixins import DynamicFieldsMixin
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import filters, permissions, status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .models import Photo, Photographer
from .permissions import IsStaffOrReadOnly
from .serializers import PhotographerSerializer, PhotoSerializer


class PhotoPagination(PageNumberPagination):
    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 500


class PhotographerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    read-only endpoint for listing and retrieving photographers.
    """

    queryset = Photographer.objects.all()
    serializer_class = PhotographerSerializer
    permission_classes = [IsStaffOrReadOnly]


# using django-restql to minimize data returned if desired:
# https://yezyilomo.github.io/django-restql/
class PhotoViewSet(DynamicFieldsMixin, viewsets.ModelViewSet):
    queryset = Photo.objects.all().select_related("photographer").order_by("id")
    permission_classes = [IsStaffOrReadOnly]
    serializer_class = PhotoSerializer
    pagination_class = PhotoPagination

    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = [
        "pexels_id",
        "photographer__id",
        "photographer__name",
        "photographer__pexels_id",
    ]
    search_fields = ["alt", "photographer__name"]

    def get_serializer(self, *args, **kwargs):
        """
        Override to pass the 'fields' query param automatically. (getting django-restql working was a little tricky...)
        """
        request = self.request
        if request and "fields" in request.query_params:
            kwargs["fields"] = request.query_params.get("fields").split(",")
        return super().get_serializer(*args, **kwargs)

    def perform_create(self, serializer):
        # this allows the payload to include "photographer": <id>
        photographer_id = self.request.data.get("photographer")
        if photographer_id:
            photographer = Photographer.objects.get(id=photographer_id)
            serializer.save(photographer=photographer)
        else:
            serializer.save()

    def list(self, request, *args, **kwargs):
        """
        lists all photos with optional search and filters.
        """
        return super().list(request, *args, **kwargs)

    # I actually know that DRF can make this code more minimal/and "magic"
    # but I prefer to see each method written out like this:
    def create(self, request, *args, **kwargs):
        """
        creates a new photo
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        """
        updates existing photos
        """
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
