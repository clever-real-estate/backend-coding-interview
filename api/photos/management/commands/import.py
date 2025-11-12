import csv
import os

from django.core.management.base import BaseCommand, CommandError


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
                print(f"Row: {row['id']}")
