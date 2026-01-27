from django.core.management.base import BaseCommand, CommandError
from photos.models import Photo
from photos.photo_utils import create
import csv

class Command(BaseCommand):

    help = "import photo meta data"

    def handle(self, *args, **options):
        arg_names = ['id', 'height', 'width', 'url', 'photographer_name', 'photographer_url', 'photographer_id', 'avg_color', 'large2x_url', 'large_url', 'medium_url', 'small_url', 'portrait_url', 'landscape_url', 'tiny_url', 'alt']
        field_names = []
        replace = { 'id':'origional_id',
            'photographer_id':'origional_photographer_id',
        }

        counted = 0
        with open('../photos.csv') as csvfile:
            importer = csv.reader(csvfile)
            for row in importer:
                if len(field_names) == 0:
                    field_names = row
                else:
                    args = {}
                    for arg_name, arg in zip(arg_names, row):
                        if arg_name in replace:
                            arg_name = replace[arg_name]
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

