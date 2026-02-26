from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.photos.filters import PhotoFilter, PhotographerFilter
from apps.photos.models import Photo, Photographer, PhotoVariant

from .permissions import IsEditorOrReadOnly
from .serializers import (
    PhotographerReadSerializer,
    PhotographerWriteSerializer,
    PhotoReadSerializer,
    PhotoVariantReadSerializer,
    PhotoVariantWriteSerializer,
    PhotoWriteSerializer,
)


class ReadWriteSerializerMixin:
    read_serializer_class = None

    def get_read_serializer(self, *args, **kwargs):
        kwargs.setdefault("context", self.get_serializer_context())
        return self.read_serializer_class(*args, **kwargs)

    def create(self, request, *args, **kwargs):
        write_serializer = self.get_serializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        self.perform_create(write_serializer)

        read_serializer = self.get_read_serializer(write_serializer.instance)
        headers = self.get_success_headers(read_serializer.data)

        return Response(read_serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()

        write_serializer = self.get_serializer(instance, data=request.data, partial=partial)
        write_serializer.is_valid(raise_exception=True)
        self.perform_update(write_serializer)

        read_serializer = self.get_read_serializer(write_serializer.instance)
        return Response(read_serializer.data)


class PhotoViewSet(ReadWriteSerializerMixin, viewsets.ModelViewSet):
    """
    API endpoint that allows photos to be viewed or edited.
    """

    read_serializer_class = PhotoReadSerializer
    queryset = (
        Photo.objects.all()
        .select_related("photographer")
        .prefetch_related("variants")
        .order_by("-created_at")
    )
    permission_classes = [IsEditorOrReadOnly]

    filterset_class = PhotoFilter

    search_fields = ["alt", "photographer__name"]

    ordering_fields = [
        "original_width",
        "original_height",
        "created_at",
        "updated_at",
        "external_id",
    ]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return PhotoReadSerializer
        return PhotoWriteSerializer


class PhotographerViewSet(ReadWriteSerializerMixin, viewsets.ModelViewSet):
    """
    API endpoint that allows photographers to be viewed or edited.
    """

    read_serializer_class = PhotographerReadSerializer
    queryset = Photographer.objects.all().order_by("-created_at")
    permission_classes = [IsEditorOrReadOnly]

    filterset_class = PhotographerFilter

    search_fields = ["name", "profile_url", "external_id"]

    ordering_fields = ["name", "profile_url", "external_id", "created_at", "updated_at"]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return PhotographerReadSerializer
        return PhotographerWriteSerializer


class PhotoVariantViewSet(ReadWriteSerializerMixin, viewsets.ModelViewSet):
    """
    API endpoint that allows photo variants to be viewed or edited.
    """

    read_serializer_class = PhotoVariantReadSerializer
    queryset = PhotoVariant.objects.all().order_by("-created_at")
    permission_classes = [IsEditorOrReadOnly]

    filterset_class = None  # No filters needed for variants
    pagination_class = None

    ordering_fields = ["variant_type", "image_url", "created_at", "updated_at"]

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return PhotoVariantReadSerializer
        return PhotoVariantWriteSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        photo_pk = self.kwargs.get("photo_pk")
        if photo_pk is not None:
            queryset = queryset.filter(photo_id=photo_pk)

        return queryset

    def perform_create(self, serializer):
        serializer.save(photo_id=self.kwargs["photo_pk"])
