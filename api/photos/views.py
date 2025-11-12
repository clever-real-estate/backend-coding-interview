from rest_framework import generics
from rest_framework.permissions import IsAdminUser

from photos.models import Photo

class PhotosList(generics.ListCreateAPIView):
    queryset = Photo.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]