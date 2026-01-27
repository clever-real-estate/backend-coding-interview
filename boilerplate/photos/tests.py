from django.test import TestCase
from photos.models import Photo
from io import StringIO
from django.core.management import call_command

# Create your tests here.

class ImportPhotoTest(TestCase):

    def test_can_import(self):
        out = StringIO()
        call_command("import", stdout=out)
        self.assertIn('Successfully imported photos', out.getvalue())
    

