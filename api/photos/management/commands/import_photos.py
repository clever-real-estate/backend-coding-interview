import csv
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction

from photos.models import Photo, Photographer


class Command(BaseCommand):
    help = "imports photos and photographers from a csv file"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            help="Path to the csv file",
            required=True,
        )

    def handle(self, *args, **options):
        file_path = options["file"]

        if not os.path.isfile(file_path):
            raise CommandError(f"File not found at: {file_path}")

        self.stdout.write(f"Importing data from {file_path}")

        try:
            with open(file_path, "r", newline="") as csvfile:
                dictreader = csv.DictReader(csvfile)

                if not dictreader.fieldnames:
                    raise CommandError("Invalid CSV format: missing header row")

                count_created = 0
                count_existing = 0

                for row_num, row in enumerate(dictreader, start=2):
                    try:
                        required_fields = [
                            "id",
                            "width",
                            "height",
                            "url",
                            "photographer",
                            "photographer_url",
                            "photographer_id",
                            "avg_color",
                            "src.original",
                            "alt",
                        ]
                        for f in required_fields:
                            if f not in row or row[f] == "":
                                raise KeyError(
                                    f"Missing or empty column '{f}' on line {row_num}"
                                )

                        photographer, _ = Photographer.objects.get_or_create(
                            pexels_id=row["photographer_id"],
                            defaults={
                                "name": row["photographer"],
                                "url": row["photographer_url"],
                            },
                        )

                        with transaction.atomic():
                            photo, created = Photo.objects.get_or_create(
                                pexels_id=row["id"],
                                defaults={
                                    "width": row["width"],
                                    "height": row["height"],
                                    "url": row["url"],
                                    "photographer": photographer,
                                    "avg_color": row["avg_color"],
                                    "src_original": row["src.original"],
                                    "alt": row["alt"],
                                },
                            )

                            if created:
                                count_created += 1
                                self.stdout.write(
                                    self.style.SUCCESS(
                                        f"Created new photo {photo.pexels_id}"
                                    )
                                )
                            else:
                                count_existing += 1
                                self.stdout.write(
                                    self.style.WARNING(
                                        f"Existing photo {photo.pexels_id}"
                                    )
                                )

                    except KeyError as e:
                        raise CommandError(f"Missing required CSV column or data: {e}")
                    except IntegrityError as e:
                        raise CommandError(
                            f"Database integrity error at line {row_num}: {e}"
                        )
                    except Exception as e:
                        raise CommandError(f"Unexpected error on line {row_num}: {e}")

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Import complete. Created: {count_created}, Existing: {count_existing}"
                    )
                )

        except csv.Error as e:
            raise CommandError(f"Invalid CSV format: {e}")
        except UnicodeDecodeError:
            raise CommandError("Invalid file encoding — expected UTF-8 text file")
        except Exception as e:
            raise CommandError(f"Import failed: {e}")
