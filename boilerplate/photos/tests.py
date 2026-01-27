from django.test import TestCase, Client
from photos.models import Photo
from io import StringIO
from django.core.management import call_command
from django.contrib.auth.models import User

# Create your tests here.

class ImportPhotoTest(TestCase):

    def test_can_import(self):
        out = StringIO()
        call_command("import", stdout=out)
        self.assertIn('Successfully imported photos', out.getvalue())
    
class PhotoApiTest(TestCase):
    def setUp(self):
        out = StringIO()
        call_command("import", stdout=out)
        self.assertIn('Successfully imported photos', out.getvalue())
        self.user = User.objects.create_user(username="next", password="next")
        self.user.save()


    def test_url_exists(self):
       c = Client()
       response = c.get("/photos/")
       self.assertEqual(200, response.status_code, response)


    def test_photo_url_requires_auth(self):
       c = Client()
       response = c.get("/photos/photos/")
       self.assertEqual(403, response.status_code, 'anonymous request should be forbidden')

       response = c.login(username= "next", password='next')
       response = c.get("/photos/photos/")
       self.assertEqual(200, response.status_code, 'I just logged in')
     
