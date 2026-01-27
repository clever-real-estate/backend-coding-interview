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

    queryset = Photo.objects.all().order_by("-origional_id")
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def retrieve(self, request, pk=None):
       queryset = Photo.objects.filter(origional_id=pk)
       photo = get_object_or_404(queryset)
       serializer = PhotoSerializer(photo, context={'request': request})
       return Response(serializer.data)


class PhotographerViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows groups to be viewed or edited.
    """

    queryset = Photographer.objects.all().order_by("name")
    serializer_class = PhotographerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def retrieve(self, request, pk=None):
       queryset = Photographer.objects.filter(origional_id=pk)
       photographer = get_object_or_404(queryset)
       print(photographer, pk)
       serializer = PhotographerSerializer(photographer, context={'request': request})
       return Response(serializer.data)

