from django.test import TestCase, Client
from photos.models import Photo, Photographer
from io import StringIO
from django.core.management import call_command
from django.contrib.auth.models import User

# Create your tests here.

class ImportPhotoTest(TestCase):

    def test_can_import(self):
        out = StringIO()
        call_command("import", stdout=out)
        self.assertIn('Successfully imported photos', out.getvalue())
    
class PhotoAuthTest(TestCase):
    def setUp(self):
        self.username = 'PhotoAuthTest'
        self.password = 'PhotoAuthTest'
        self.user = User.objects.create_user(username=self.username, password=(self.password))
        self.user.save()


    def test_url_exists(self):
       c = Client()
       response = c.get("/photos/")
       self.assertEqual(200, response.status_code, response)


    def test_photo_url_requires_auth(self):
       c = Client()
       response = c.get("/photos/photos/")
       self.assertEqual(403, response.status_code, 'anonymous request should be forbidden')

       response = c.login(username= self.username, password=self.password)
       response = c.get("/photos/photos/")
       self.assertEqual(200, response.status_code, 'I just logged in')
     
    
class PhotoApiTest(TestCase):
    def setUp(self):
        out = StringIO()
        call_command("import", stdout=out)
        self.assertIn('Successfully imported photos', out.getvalue())
        self.auth_args = {"username":"me", "password":"also me"}
        self.user = User.objects.create_user(**self.auth_args)
        self.user.save()
        self.client.login(**self.auth_args)

    def test_photo_url_get_photo_by_origional_id(self):
        photo1 = Photo.objects.first()
        url = "/photos/photos/{}/".format(photo1.origional_id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(photo1.origional_id))

    def test_photo_url_get_photographer_by_origional_id(self):
        photographer = Photographer.objects.first()
        url = "/photos/photographers/{}/".format(photographer.origional_id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photographer id {}'.format(photographer.origional_id))
     
