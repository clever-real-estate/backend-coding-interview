from rest_framework import viewsets
from photos.models import Photo
from photos.serializers import PhotoSerializer

class PhotoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Photo.objects.all()
    serializer_class = PhotoSerializer