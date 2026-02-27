import csv
import io

from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.photos.models import (
    ImportJob,
    ImportJobError,
    Photo,
    Photographer,
    PhotoVariant,
)

# ========================================================
# Errors
# ========================================================


class MissingColumnsError(ValidationError):
    def __init__(self, missing_columns: set[str]):
        message = f"Missing required columns: {', '.join(missing_columns)}"
        super().__init__(message)
        self.missing_columns = missing_columns


class MalformedCSVError(ValidationError):
    def __init__(self):
        message = "Uploaded file is either malformed or not a valid CSV."
        super().__init__(message)


# ========================================================
# Service
# ========================================================


class PhotoCSVImportService:
    REQUIRED_COLUMNS = {
        "id",
        "width",
        "height",
        "url",
        "photographer",
        "photographer_url",
        "photographer_id",
        "avg_color",
        "alt",
        # src.* columns handled separately
    }

    VARIANT_COLUMNS = {
        "src.original": "original",
        "src.large2x": "large2x",
        "src.large": "large",
        "src.medium": "medium",
        "src.small": "small",
        "src.portrait": "portrait",
        "src.landscape": "landscape",
        "src.tiny": "tiny",
    }

    def __init__(self, file, created_by):
        self.file = file
        self.created_by = created_by
        self.import_job = None

    def run(self):
        self.import_job = ImportJob.objects.create(
            status=ImportJob.Status.PROCESSING,
            created_by=self.created_by,
            started_at=timezone.now(),
        )

        # Wrap binary file in text mode for csv.DictReader
        text_file = io.TextIOWrapper(self.file, encoding="utf-8")
        try:
            reader = csv.DictReader(text_file)

            self._validate_columns(reader.fieldnames)
        except (csv.Error, UnicodeDecodeError) as exc:
            self.import_job.mark_failed()
            raise MalformedCSVError() from exc

        for row_number, row in enumerate(reader, start=1):
            self.import_job.total_rows += 1
            try:
                self._process_row(row)
                self.import_job.processed_rows += 1
            except IntegrityError as exc:
                exc_message = str(exc)
                if "unique constraint" in exc_message and "external_id" in exc_message:
                    self._record_error(
                        row_number,
                        row,
                        f"Photo with external_id {row.get('id', 'N/A')} already exists.",
                    )
                else:
                    self._record_error(row_number, row, f"Database integrity error: {exc_message}")
            except Exception as exc:
                self._record_error(row_number, row, str(exc))

        self._finalize()
        return self.import_job

    def _validate_columns(self, columns):
        missing = self.REQUIRED_COLUMNS - set(columns)
        if missing:
            # Set status to FAILED immediately if required columns are missing, since we can't process any rows
            self.import_job.mark_failed()
            raise MissingColumnsError(missing)

    def _process_row(self, row):
        with transaction.atomic():
            photographer = self._get_or_create_photographer(row)

            photo = Photo.objects.create(
                external_id=row["id"],
                original_width=row["width"],
                original_height=row["height"],
                source_page_url=row["url"],
                avg_color=row.get("avg_color"),
                alt=row.get("alt"),
                photographer=photographer,
                import_job=self.import_job,
            )

            self._create_variants(photo, row)

    def _get_or_create_photographer(self, row):
        return Photographer.objects.get_or_create(
            external_id=row["photographer_id"],
            defaults={
                "name": row["photographer"],
                "profile_url": row["photographer_url"],
            },
        )[0]

    def _create_variants(self, photo, row):
        variants = []
        for column, variant_type in self.VARIANT_COLUMNS.items():
            url = row.get(column)
            if url:
                variants.append(
                    PhotoVariant(
                        photo=photo,
                        variant_type=variant_type,
                        image_url=url,
                    )
                )
        PhotoVariant.objects.bulk_create(variants)

    def _record_error(self, row_number, row: dict[str, str], message):
        external_id = row.get("id", None)

        ImportJobError.objects.create(
            import_job=self.import_job,
            csv_row_number=row_number,
            external_id=external_id,
            error_message=message,
        )
        self.import_job.error_count += 1

    def _finalize(self):
        self.import_job.status = (
            ImportJob.Status.FAILED if self.import_job.error_count else ImportJob.Status.COMPLETE
        )
        self.import_job.completed_at = timezone.now()
        self.import_job.save()
