from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.generics import get_object_or_404
from rest_framework.parsers import FileUploadParser
from rest_framework.response import Response

from apps.photos.filters import ImportJobFilter, PhotoFilter, PhotographerFilter
from apps.photos.models import ImportJob, ImportJobError, Photo, Photographer, PhotoVariant
from apps.photos.services.import_service import PhotoCSVImportService
from config.open_api_docs import examples as ex
from config.pagination import StandardResultsSetPagination
from config.throttling import ImportJobsThrottle, PhotographersThrottle, PhotosThrottle

from .permissions import IsEditor, IsEditorOrReadOnly
from .serializers import (
    ImportJobErrorSerializer,
    ImportJobSerializer,
    PhotographerSerializer,
    PhotoSerializer,
    PhotoVariantSerializer,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Photos
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        operation_id="list_photos",
        tags=["photos"],
        examples=[ex.LIST_PHOTOS],
    ),
    retrieve=extend_schema(
        operation_id="retrieve_photo",
        tags=["photos"],
        examples=[ex.RETRIEVE_PHOTO],
    ),
    create=extend_schema(
        operation_id="create_photo",
        tags=["photos"],
        examples=[ex.CREATE_PHOTO_REQUEST, ex.CREATE_PHOTO_RESPONSE],
    ),
    update=extend_schema(
        operation_id="update_photo",
        tags=["photos"],
        examples=[ex.UPDATE_PHOTO_REQUEST, ex.UPDATE_PHOTO_RESPONSE],
    ),
    partial_update=extend_schema(
        operation_id="partial_update_photo",
        tags=["photos"],
        examples=[ex.PARTIAL_UPDATE_PHOTO_REQUEST, ex.PARTIAL_UPDATE_PHOTO_RESPONSE],
    ),
    destroy=extend_schema(operation_id="destroy_photo", tags=["photos"]),
)
class PhotoViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows photos to be viewed or edited.
    """

    serializer_class = PhotoSerializer
    queryset = (
        Photo.objects.all()
        .select_related("photographer")
        .prefetch_related("variants")
        .order_by("-created_at")
    )
    permission_classes = [IsEditorOrReadOnly]
    throttle_classes = [PhotosThrottle]

    filterset_class = PhotoFilter

    search_fields = ["alt", "photographer__name"]

    ordering_fields = [
        "original_width",
        "original_height",
        "created_at",
        "updated_at",
        "external_id",
    ]


# ---------------------------------------------------------------------------
# Photographers
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        operation_id="list_photographers",
        tags=["photographers"],
        examples=[ex.LIST_PHOTOGRAPHERS],
    ),
    retrieve=extend_schema(
        operation_id="retrieve_photographer",
        tags=["photographers"],
        examples=[ex.RETRIEVE_PHOTOGRAPHER],
    ),
    create=extend_schema(
        operation_id="create_photographer",
        tags=["photographers"],
        examples=[ex.CREATE_PHOTOGRAPHER_REQUEST, ex.CREATE_PHOTOGRAPHER_RESPONSE],
    ),
    update=extend_schema(
        operation_id="update_photographer",
        tags=["photographers"],
        examples=[ex.UPDATE_PHOTOGRAPHER_REQUEST, ex.UPDATE_PHOTOGRAPHER_RESPONSE],
    ),
    partial_update=extend_schema(
        operation_id="partial_update_photographer",
        tags=["photographers"],
        examples=[ex.PARTIAL_UPDATE_PHOTOGRAPHER_REQUEST, ex.PARTIAL_UPDATE_PHOTOGRAPHER_RESPONSE],
    ),
    destroy=extend_schema(operation_id="destroy_photographer", tags=["photographers"]),
)
class PhotographerViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows photographers to be viewed or edited.
    """

    serializer_class = PhotographerSerializer
    queryset = Photographer.objects.all().order_by("-created_at")
    permission_classes = [IsEditorOrReadOnly]
    throttle_classes = [PhotographersThrottle]

    filterset_class = PhotographerFilter

    search_fields = ["name", "profile_url", "external_id"]

    ordering_fields = ["name", "profile_url", "external_id", "created_at", "updated_at"]


# ---------------------------------------------------------------------------
# Photo Variants (nested under /photos/{photo_pk}/variants/)
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        operation_id="list_photo_variants",
        tags=["photo-variants"],
        examples=[ex.LIST_PHOTO_VARIANTS],
    ),
    retrieve=extend_schema(
        operation_id="retrieve_photo_variant",
        tags=["photo-variants"],
        examples=[ex.RETRIEVE_PHOTO_VARIANT],
    ),
    create=extend_schema(
        operation_id="create_photo_variant",
        tags=["photo-variants"],
        examples=[ex.CREATE_PHOTO_VARIANT_REQUEST, ex.CREATE_PHOTO_VARIANT_RESPONSE],
    ),
    update=extend_schema(
        operation_id="update_photo_variant",
        tags=["photo-variants"],
        examples=[ex.UPDATE_PHOTO_VARIANT_REQUEST, ex.UPDATE_PHOTO_VARIANT_RESPONSE],
    ),
    partial_update=extend_schema(
        operation_id="partial_update_photo_variant",
        tags=["photo-variants"],
        examples=[
            ex.PARTIAL_UPDATE_PHOTO_VARIANT_REQUEST,
            ex.PARTIAL_UPDATE_PHOTO_VARIANT_RESPONSE,
        ],
    ),
    destroy=extend_schema(operation_id="destroy_photo_variant", tags=["photo-variants"]),
)
class PhotoVariantViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows photo variants to be viewed or edited.
    """

    serializer_class = PhotoVariantSerializer
    queryset = PhotoVariant.objects.all().order_by("-created_at")
    permission_classes = [IsEditorOrReadOnly]
    throttle_classes = [PhotosThrottle]

    filterset_class = None  # No filters needed for variants
    pagination_class = None

    ordering_fields = ["variant_type", "image_url", "created_at", "updated_at"]

    def get_queryset(self):
        photo_pk = self.kwargs.get("photo_pk")
        if photo_pk is not None:
            get_object_or_404(Photo, pk=photo_pk)
            return super().get_queryset().filter(photo_id=photo_pk)

        return super().get_queryset()

    def perform_create(self, serializer):
        serializer.save(photo_id=self.kwargs["photo_pk"])


# ---------------------------------------------------------------------------
# Import Jobs
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        operation_id="list_import_jobs",
        tags=["import-jobs"],
        examples=[ex.LIST_IMPORT_JOBS],
    ),
    retrieve=extend_schema(
        operation_id="retrieve_import_job",
        tags=["import-jobs"],
        examples=[ex.RETRIEVE_IMPORT_JOB],
    ),
)
class ImportJobViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """
    API endpoint that allows import jobs to be created and listed.
    """

    parser_classes = [LenientFileUploadParser]
    permission_classes = [IsEditor]
    throttle_classes = [ImportJobsThrottle]

    filterset_class = ImportJobFilter

    serializer_class = ImportJobSerializer
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return ImportJob.objects.all().order_by("-created_at")

    @extend_schema(
        operation_id="create_import_job",
        tags=["import-jobs"],
        request={"text/csv": {"type": "string", "format": "binary"}},
        responses={201: ImportJobSerializer},
        description=(
            "Upload a CSV file to start a photo import job. "
            "Send the raw CSV content as the request body with `Content-Type: text/csv`. "
            "The job runs synchronously and the completed job object is returned. "
            "Rows that fail are recorded as errors; the job continues processing remaining rows.\n\n"
            "Example cURL request:\n"
            f"{ex.CREATE_IMPORT_JOB_CURL_MD}"
        ),
        examples=[ex.CREATE_IMPORT_JOB_RESPONSE],
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file = serializer.validated_data["file"]

        importer = PhotoCSVImportService(file, request.user)
        job = importer.run()

        return Response(self.get_serializer(job).data, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# Import Job sub-resources (nested under /import-jobs/{import_job_pk}/)
# ---------------------------------------------------------------------------


@extend_schema_view(
    list=extend_schema(
        operation_id="list_import_job_errors",
        tags=["import-jobs"],
        examples=[ex.LIST_IMPORT_JOB_ERRORS],
    )
)
class ImportJobErrorViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Lists errors for a specific import job.
    """

    serializer_class = ImportJobErrorSerializer
    permission_classes = [IsEditor]
    throttle_classes = [ImportJobsThrottle]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        # Avoid raising a KeyError during schema generation
        if getattr(self, "swagger_fake_view", False):
            return ImportJobError.objects.none()
        get_object_or_404(ImportJob, pk=self.kwargs["import_job_pk"])
        return ImportJobError.objects.filter(import_job_id=self.kwargs["import_job_pk"]).order_by(
            "csv_row_number"
        )


@extend_schema_view(
    list=extend_schema(
        operation_id="list_import_job_photos",
        tags=["import-jobs", "photos"],
        examples=[ex.LIST_IMPORT_JOB_PHOTOS],
    )
)
class ImportJobPhotoViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Lists photos created by a specific import job.
    """

    serializer_class = PhotoSerializer
    permission_classes = [IsEditor]
    throttle_classes = [ImportJobsThrottle]
    pagination_class = StandardResultsSetPagination

    filterset_class = PhotoFilter
    search_fields = ["alt", "photographer__name"]
    ordering_fields = [
        "original_width",
        "original_height",
        "created_at",
        "updated_at",
        "external_id",
    ]

    def get_queryset(self):
        # Avoid raising a KeyError during schema generation
        if getattr(self, "swagger_fake_view", False):
            return Photo.objects.none()
        get_object_or_404(ImportJob, pk=self.kwargs["import_job_pk"])
        return (
            Photo.objects.filter(import_job_id=self.kwargs["import_job_pk"])
            .select_related("photographer")
            .prefetch_related("variants")
            .order_by("-created_at")
        )
