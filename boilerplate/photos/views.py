# from django.shortcuts import render
# Create your views here.

from rest_framework import permissions, viewsets
from django.shortcuts import get_object_or_404
from rest_framework.response import Response

from photos.models import Photographer, Photo
from photos.serializers import PhotographerSerializer, PhotoSerializer

class PhotoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """

    queryset = Photo.objects.all().order_by("id")
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]

class PhotographerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """

    queryset = Photographer.objects.all().order_by("id")
    serializer_class = PhotographerSerializer
    permission_classes = [permissions.IsAuthenticated]
