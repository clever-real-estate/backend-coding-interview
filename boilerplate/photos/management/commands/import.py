from django.core.management.base import BaseCommand, CommandError
from photos.models import Photo
from photos.photo_utils import create
import csv

class Command(BaseCommand):

    help = "import photo meta data"

    def handle(self, *args, **options):
        # arg_names = ['id', 'width', 'height', 'url', 'photographer_name', 'photographer_url', 'photographer_id', 'avg_color', 'original_url', 'large2x_url', 'large_url', 'medium_url', 'small_url', 'portrait_url', 'landscape_url', 'tiny_url', 'alt']
        field_names = []

        counted = 0
        with open('../photos.csv') as csvfile:
            importer = csv.reader(csvfile)
            for row in importer:
                if len(field_names) == 0:
                    field_names = row
                else:
                    args = {}
                    for arg_name, arg in zip(Photo.arg_names, row):
                        args[arg_name] = arg
                             
                    try:
                        new_photo = create(**args)
                        counted += 1
                    except Exception as error:
                        self.stderr.write(
                            self.style.WARN('failed to import photo id "%s": %s'.format(row[0], error))
    
                        )
            self.stdout.write(
                self.style.SUCCESS('Successfully imported photos')
            )

