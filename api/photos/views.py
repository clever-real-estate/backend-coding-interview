from rest_framework import viewsets

from photos.models import Photo
from photos.serializers import PhotoSerializer

from .pagination import PhotoPagination


class PhotoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Photo.objects.all().order_by("id")
    serializer_class = PhotoSerializer
    pagination_class = PhotoPagination
