# from django.shortcuts import render
# Create your views here.

from photos.models import Photographer, Photo
from rest_framework import permissions, viewsets

from photos.serializers import PhotographerSerializer, PhotoSerializer


class PhotoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to be viewed or edited.
    """

    queryset = Photo.objects.all().order_by("-id")
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]


class PhotographerViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """

    queryset = Photographer.objects.all().order_by("name")
    serializer_class = PhotographerSerializer
    permission_classes = [permissions.IsAuthenticated]

