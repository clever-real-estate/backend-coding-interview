import csv
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError
from photos.models import Photo

class Command(BaseCommand):
    help = 'imports photos from csv file'

    def add_arguments(self, parser):
            parser.add_argument(
                '--file',
                type=str,
                help='file location',
                required=True,
            )

    def handle(self, *args, **options):
        file_path = options['file']

        if not os.path.isfile(file_path):
            raise CommandError(f'File not found at: {file_path}')

        self.stdout.write(f'Importing data from {file_path}')

        with open(file_path, 'r', newline='') as csvfile:
            dictreader = csv.DictReader(csvfile)

            for row in dictreader:
                try:
                    photo, created = Photo.objects.get_or_create(
                        pexels_id = row['id'],
                        width = row['width'],
                        height = row['height'],
                        url = row['url'],
                        photographer = row['photographer'],
                        photographer_url = row['photographer_url'],
                        photographer_id = row['photographer_id'],
                        avg_color = row['avg_color'],
                        src_original = row['src.original'],
                        alt = row['alt']
                    )

                    if created:
                        print("New photo created:", photo.pexels_id)
                    else:
                        print("Existing photo untouched:", photo.pexels_id)
                except IntegrityError as e:
                    raise(e)
