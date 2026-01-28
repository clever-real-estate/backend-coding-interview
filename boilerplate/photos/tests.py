from django.test import TestCase, Client
from io import StringIO
from django.core.management import call_command
from django.contrib.auth.models import User

from photos.models import Photo, Photographer
from photos.new_photo_data import PhotoData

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

    def test_photo_url_get_photo_by_id(self):
        photo = Photo.objects.first()
        url = "/photos/photos/{}/".format(photo.id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(photo.id))

    def test_photo_url_delete_photo_by_id(self):
        photo = Photo.objects.first()
        url = "/photos/photos/{}/".format(photo.id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(photo.id))
        response = self.client.delete(url)
        self.assertGreaterEqual(response.status_code, 200, 'failed to delete photo id {}'.format(photo.id))
        self.assertLess(response.status_code, 300, 'failed to delete photo id {}'.format(photo.id))
        response = self.client.get(url)
        self.assertEqual(404, response.status_code, 'shoild fail to find photo id {}'.format(photo.id))

    def test_photo_patch_photo_by_id(self):
        photo = Photo.objects.last()
        url = "/photos/photos/{}/".format(photo.id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(photo.id))
        new_photo = { 'width': photo.width * 2}
        response = self.client.patch(url, new_photo, content_type='application/json')
        self.assertGreaterEqual(response.status_code, 200, 'failed to patch photo id {}'.format(photo.id))
        patched_photo = Photo.objects.last()
        self.assertNotEqual(photo.width, patched_photo.width,'failed to update width photo id {}'.format(photo.id))

    def test_photo_create(self):
    
        new_photo = {}
        for (key, val) in PhotoData.items():
            if key != 'src':
                new_photo[key] = val
            else:
                for (kind, link) in val.items():
                   new_photo[kind + "_url"] = link

        url = "/photos/photos/"
        response = self.client.post(url, new_photo, content_type='application/json')
        self.assertGreaterEqual(response.status_code, 200, 'failed to create photo id {}'.format(new_photo['id']))
        self.assertLess(response.status_code, 300, 'failed to create photo id {}'.format(new_photo['id']))
        response = self.client.get(url + '{}/'.format(new_photo['id']))
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(new_photo['id']))

    def test_photo_create_with_photographer_id(self):
    
        new_photo = {}
        photographer = Photographer.objects.last()
        for (key, val) in PhotoData.items():
            if key != 'src':
                if 'photographer' in key:
                    continue
                new_photo[key] = val
            else:
                for (kind, link) in val.items():
                   new_photo[kind + "_url"] = link

        new_photo['photographer'] = photographer.id
        url = "/photos/photos/"
        response = self.client.post(url, new_photo, content_type='application/json')
        self.assertGreaterEqual(response.status_code, 200, 'failed to create photo id {}'.format(new_photo['id']))
        self.assertLess(response.status_code, 300, 'failed to create photo id {}'.format(new_photo['id']))
        response = self.client.get(url + '{}/'.format(new_photo['id']))
        self.assertEqual(200, response.status_code, 'failed to find photo id {}'.format(new_photo['id']))


    def test_photo_url_get_photographer_by_id(self):
        photographer = Photographer.objects.first()
        url = "/photos/photographers/{}/".format(photographer.id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photographer id {}'.format(photographer.id))

    def test_photo_url_May_not_delete_photographer_by_id(self):
        photographer = Photographer.objects.first()
        url = "/photos/photographers/{}/".format(photographer.id)
        response = self.client.get(url)
        self.assertEqual(200, response.status_code, 'failed to find photographer id {}'.format(photographer.id))
        response = self.client.delete(url)
        self.assertEqual(405, response.status_code, 'should refuse to delete photographer id {}'.format(photographer.id))
     
