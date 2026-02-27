from rest_framework import serializers

from .models import ImportJob, ImportJobError, Photo, Photographer, PhotoVariant


# ---------------------------------------------------------------------------
# Photographer Serializers
# ---------------------------------------------------------------------------


class PhotographerBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photographer
        fields = [
            "external_id",
            "name",
            "profile_url",
        ]


class PhotographerWriteSerializer(PhotographerBaseSerializer):
    pass


class PhotographerReadSerializer(PhotographerBaseSerializer):
    class Meta(PhotographerBaseSerializer.Meta):
        fields = PhotographerBaseSerializer.Meta.fields + ["id"]


# ---------------------------------------------------------------------------
# PhotoVariant Serializers
# ---------------------------------------------------------------------------


class PhotoVariantBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhotoVariant
        fields = [
            "variant_type",
            "image_url",
        ]


class PhotoVariantWriteSerializer(PhotoVariantBaseSerializer):
    # photo is URL-driven, injected via perform_create on the view
    pass


class PhotoVariantReadSerializer(PhotoVariantBaseSerializer):
    class Meta(PhotoVariantBaseSerializer.Meta):
        fields = PhotoVariantBaseSerializer.Meta.fields + ["id"]


# ---------------------------------------------------------------------------
# Photo Serializers
# ---------------------------------------------------------------------------


class PhotoBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photo
        fields = [
            "external_id",
            "original_width",
            "original_height",
            "source_page_url",
            "avg_color",
            "alt",
            "photographer",
            "import_job",
        ]
        read_only_fields = ["import_job"]


class PhotoWriteSerializer(PhotoBaseSerializer):
    class Meta(PhotoBaseSerializer.Meta):
        fields = PhotoBaseSerializer.Meta.fields


class PhotoReadSerializer(PhotoBaseSerializer):
    photographer = PhotographerReadSerializer(read_only=True)
    variants = PhotoVariantReadSerializer(many=True, read_only=True)
    original_aspect_ratio = serializers.FloatField(read_only=True)

    class Meta(PhotoBaseSerializer.Meta):
        fields = PhotoBaseSerializer.Meta.fields + [
            "id",
            "original_aspect_ratio",
            "variants",
            "created_at",
            "updated_at",
        ]


# ---------------------------------------------------------------------------
# ImportJob Serializers
# ---------------------------------------------------------------------------


class ImportJobErrorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportJobError
        fields = [
            "id",
            "csv_row_number",
            "external_id",
            "error_message",
            "created_at",
        ]
        read_only_fields = fields


class ImportJobSerializer(serializers.ModelSerializer):
    file = serializers.FileField(write_only=True)

    class Meta:
        model = ImportJob
        fields = [
            "id",
            "file",
            "status",
            "total_rows",
            "processed_rows",
            "error_count",
            "started_at",
            "completed_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "total_rows",
            "processed_rows",
            "error_count",
            "started_at",
            "completed_at",
            "created_at",
        ]
