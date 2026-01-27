from django.test import TestCase
from photos.models import Photo
from photos.photo_utils import create
import csv

# Create your tests here.

class PhotosTestCase(TestCase):

    def test_can_import(self):
        arg_names = ['id', 'height', 'width', 'url', 'photographer_name', 'photographer_url', 'photographer_id', 'avg_color', 'large2x_url', 'large_url', 'medium_url', 'small_url', 'portrait_url', 'landscape_url', 'tiny_url', 'alt']
        field_names = []
        replace = { 'id':'origional_id',
            'photographer_id':'origional_photographer_id',
        }

        nothing = len(Photo.objects.all())
        counted = 0
        wanted = 10
        self.assertEqual(nothing, counted)
        with open('../photos.csv') as csvfile:
            importer = csv.reader(csvfile)
            for row in importer:
                if len(field_names) == 0:
                    field_names = row
                else:
                    counted += 1
                    args = {}
                    # print(arg_names)
                    # print(row)
                    for arg_name, arg in zip(arg_names, row):
                        if arg_name in replace:
                            arg_name = replace[arg_name]
                        args[arg_name] = arg
                             
                    new_photo = create(**args)
        self.assertEqual(wanted, counted)
    

