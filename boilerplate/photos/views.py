# from django.shortcuts import render
# Create your views here.

from django.shortcuts import get_object_or_404
from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework import status
import json
import pdb

from photos.models import Photographer, Photo
from photos.serializers import PhotographerSerializer, PhotoSerializer
from photos.photo_utils import create as create_photo, create_photo_with_photographer

class PhotoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows photos to be viewed or edited.
    """

    queryset = Photo.objects.all().order_by("id")
    serializer_class = PhotoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request):
        new_photo = {}
        for (key, val) in request.data.items():
            if key == 'photographer':
                if isinstance(val, int):
                    new_photo['photographer_id'] = val
                else:
                    new_photo['photographer_name'] = val
            elif key != 'src':
                new_photo[key] = val
            else:
                for (kind, link) in val.items():
                   new_photo[kind + "_url"] = link

        if ('photographer_name' not in new_photo or 'photographer_url' not in new_photo or 'photographer_id' not in new_photo):
            if 'photographer_id' in new_photo:
                new_photo['photographer'] = Photographer.objects.get(id = new_photo['photographer_id'])
                new_photo.pop('photographer_id')
            elif 'photographer_name' in new_photo:
                new_photo['photographer'] = Photographer.objects.get(name = new_photo['photographer_name'])
                new_photo.pop('photographer_name')
            elif 'photographer_url' in new_photo:
                new_photo['photographer'] = Photographer.objects.get(url = new_photo['photographer_url'])
                new_photo.pop('photographer_url')
            photo = create_photo_with_photographer(**new_photo)
        else:
            photo = create_photo(**new_photo)
        serializer = self.get_serializer(photo)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class PhotographerViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows photographers to be viewed
    """

    queryset = Photographer.objects.all().order_by("id")
    serializer_class = PhotographerSerializer
    permission_classes = [permissions.IsAuthenticated]


