from django_restql.mixins import DynamicFieldsMixin
from rest_framework import viewsets, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .models import Photographer, Photo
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
    permission_classes = [IsStaffOrReadOnly]
    queryset = Photo.objects.all().select_related("photographer").order_by('id')
    serializer_class = PhotoSerializer
    pagination_class = PhotoPagination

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

    # I actually know that DRF can make this code more minimal/and "magic"
    # but I prefer to see each method written out like this:
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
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