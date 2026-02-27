from rest_framework import serializers

from .models import ImportJob, ImportJobError, Photo, Photographer, PhotoVariant

# ---------------------------------------------------------------------------
# Photographer Serializer
# ---------------------------------------------------------------------------


class PhotographerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photographer
        fields = ["id", "external_id", "name", "profile_url"]
        read_only_fields = ["id"]


# ---------------------------------------------------------------------------
# PhotoVariant Serializer
# ---------------------------------------------------------------------------


class PhotoVariantSerializer(serializers.ModelSerializer):
    # photo is URL-driven, injected via perform_create on the view
    class Meta:
        model = PhotoVariant
        fields = ["id", "variant_type", "image_url"]
        read_only_fields = ["id"]


# ---------------------------------------------------------------------------
# Photo Serializer
# ---------------------------------------------------------------------------


class PhotoSerializer(serializers.ModelSerializer):
    photographer = PhotographerSerializer(read_only=True)
    photographer_id = serializers.PrimaryKeyRelatedField(
        queryset=Photographer.objects.all(),
        source="photographer",
        write_only=True,
    )
    variants = PhotoVariantSerializer(many=True, read_only=True)
    original_aspect_ratio = serializers.FloatField(read_only=True)

    class Meta:
        model = Photo
        fields = [
            "id",
            "external_id",
            "original_width",
            "original_height",
            "source_page_url",
            "avg_color",
            "alt",
            "photographer",
            "photographer_id",
            "import_job",
            "original_aspect_ratio",
            "variants",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "import_job", "created_at", "updated_at"]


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
