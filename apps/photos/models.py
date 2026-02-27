from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides created_at and updated_at fields.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Photographer(TimeStampedModel):
    """
    Represents a photographer from an external dataset (such as Pexels).
    """

    external_id = models.BigIntegerField(unique=True)
    name = models.CharField(max_length=255)
    profile_url = models.URLField(max_length=2048)

    class Meta:
        indexes = [
            models.Index(fields=["external_id"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return self.name


class ImportJob(TimeStampedModel):
    """
    Tracks CSV import jobs for auditing and visibility.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETE = "complete", "Complete"
        FAILED = "failed", "Failed"

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    total_rows = models.PositiveIntegerField(default=0)
    processed_rows = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="import_jobs",
    )

    def mark_processing(self):
        self.status = self.Status.PROCESSING
        self.started_at = timezone.now()
        self.save(update_fields=["status", "started_at"])

    def mark_complete(self):
        self.status = self.Status.COMPLETE
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at"])

    def mark_failed(self):
        self.status = self.Status.FAILED
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at"])

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["error_count"]),
            models.Index(fields=["created_by"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self):
        return f"ImportJob {self.pk} - {self.status}"


class ImportJobError(models.Model):
    import_job = models.ForeignKey(ImportJob, on_delete=models.CASCADE, related_name="errors")
    csv_row_number = models.IntegerField()
    external_id = models.CharField(max_length=255, null=True, blank=True)
    error_message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["import_job", "csv_row_number"]),
        ]


class Photo(TimeStampedModel):
    """
    Canonical photo entity. Represents the asset and its metadata.
    All image representations (including original) live in PhotoVariant.
    """

    external_id = models.BigIntegerField(unique=True)

    # Original image dimensions
    original_width = models.PositiveIntegerField()
    original_height = models.PositiveIntegerField()

    # This is the webpage where the photo is displayed (NOT image file URL)
    source_page_url = models.URLField(max_length=2048)

    # Hex color like "#A1B2C3"
    avg_color = models.CharField(
        max_length=7,
        validators=[
            RegexValidator(
                regex=r"^#[0-9A-Fa-f]{6}$",
                message="avg_color must be a valid hex color (e.g. #A1B2C3).",
            )
        ],
    )

    alt = models.TextField(blank=True)

    photographer = models.ForeignKey(
        Photographer,
        on_delete=models.PROTECT,
        related_name="photos",
    )

    import_job = models.ForeignKey(
        ImportJob,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="photos",
    )

    class Meta:
        indexes = [
            models.Index(fields=["external_id"]),
            models.Index(fields=["photographer"]),
            models.Index(fields=["original_width"]),
            models.Index(fields=["original_height"]),
            models.Index(fields=["import_job"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"Photo {self.external_id}"

    @property
    def original_aspect_ratio(self):
        if self.original_height == 0:
            return None
        return self.original_width / self.original_height


class PhotoVariant(TimeStampedModel):
    """
    Represents a specific image representation of a Photo
    (original, large, medium, small, etc.)
    """

    class VariantType(models.TextChoices):
        ORIGINAL = "original", "Original"
        LARGE2X = "large2x", "Large 2x"
        LARGE = "large", "Large"
        MEDIUM = "medium", "Medium"
        SMALL = "small", "Small"
        PORTRAIT = "portrait", "Portrait"
        LANDSCAPE = "landscape", "Landscape"
        TINY = "tiny", "Tiny"

    photo = models.ForeignKey(
        Photo,
        on_delete=models.CASCADE,
        related_name="variants",
    )

    variant_type = models.CharField(
        max_length=20,
        choices=VariantType.choices,
    )

    image_url = models.URLField(max_length=2048)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["photo", "variant_type"],
                name="unique_photo_variant_type",
            )
        ]
        indexes = [
            models.Index(fields=["photo"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.photo.external_id} - {self.variant_type}"
