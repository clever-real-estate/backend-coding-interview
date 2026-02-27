from rest_framework import mixins, status, viewsets
from rest_framework.generics import get_object_or_404
from rest_framework.parsers import FileUploadParser
from rest_framework.response import Response

from apps.photos.filters import ImportJobFilter, PhotoFilter, PhotographerFilter
from apps.photos.models import ImportJob, ImportJobError, Photo, Photographer, PhotoVariant
from apps.photos.services.import_service import PhotoCSVImportService
from config.pagination import StandardResultsSetPagination

from .permissions import IsEditor, IsEditorOrReadOnly
from .serializers import (
    ImportJobErrorSerializer,
    ImportJobSerializer,
    PhotographerReadSerializer,
    PhotographerWriteSerializer,
    PhotoReadSerializer,
    PhotoVariantReadSerializer,
    PhotoVariantWriteSerializer,
    PhotoWriteSerializer,
)


class LenientFileUploadParser(FileUploadParser):
    """
    A FileUploadParser that tolerates missing or malformed
    Content-Disposition filenames.

    If a filename cannot be extracted, a safe default is used
    instead of raising an exception.
    """

    DEFAULT_FILENAME = "upload.csv"

    def get_filename(self, stream, media_type, parser_context):
        try:
            filename = super().get_filename(stream, media_type, parser_context)
        except Exception:
            # DRF raises when Content-Disposition is missing or invalid.
            # We intentionally fall back to a default filename.
            return self.DEFAULT_FILENAME

        return filename or self.DEFAULT_FILENAME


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
        photo_pk = self.kwargs.get("photo_pk")
        if photo_pk is not None:
            get_object_or_404(Photo, pk=photo_pk)
            return super().get_queryset().filter(photo_id=photo_pk)

        return super().get_queryset()

    def perform_create(self, serializer):
        serializer.save(photo_id=self.kwargs["photo_pk"])


class ImportJobViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    API endpoint that allows import jobs to be created and listed.
    """

    parser_classes = [LenientFileUploadParser]
    permission_classes = [IsEditor]

    filterset_class = ImportJobFilter

    serializer_class = ImportJobSerializer
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return ImportJob.objects.all().order_by("-created_at")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file = serializer.validated_data["file"]

        importer = PhotoCSVImportService(file, request.user)
        job = importer.run()

        return Response(self.get_serializer(job).data, status=status.HTTP_201_CREATED)


class ImportJobErrorViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Lists errors for a specific import job.
    """

    serializer_class = ImportJobErrorSerializer
    permission_classes = [IsEditor]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        get_object_or_404(ImportJob, pk=self.kwargs["import_job_pk"])
        return ImportJobError.objects.filter(import_job_id=self.kwargs["import_job_pk"]).order_by(
            "csv_row_number"
        )


class ImportJobPhotoViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Lists photos created by a specific import job.
    """

    serializer_class = PhotoReadSerializer
    permission_classes = [IsEditor]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        get_object_or_404(ImportJob, pk=self.kwargs["import_job_pk"])
        return (
            Photo.objects.filter(import_job_id=self.kwargs["import_job_pk"])
            .select_related("photographer")
            .prefetch_related("variants")
            .order_by("-created_at")
        )
