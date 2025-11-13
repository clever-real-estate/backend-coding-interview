from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from photos.models import Photo, Photographer


class PhotoAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin_user = User.objects.create_user(
            username="admin_user", password="adminpass", is_staff=True
        )

        self.general_user = User.objects.create_user(
            username="general_user", password="userpass", is_staff=False
        )

        self.photographer = Photographer.objects.create(
            name="Bob Ross", pexels_id=12345, url="https://pexels.com/@test"
        )

        self.photo = Photo.objects.create(
            pexels_id=1,
            width=3888,
            height=5184,
            url="https://www.pexels.com/photo/test",
            photographer=self.photographer,
            avg_color="#333831",
            src_original="https://images.pexels.com/photos/21751820/pexels-photo-21751820.jpeg",
            alt="A small island surrounded by trees in the middle of a lake",
        )

    # Admin user tests
    def test_admin_can_create_photo(self):
        self.client.force_authenticate(user=self.admin_user)
        payload = {
            "pexels_id": 2,
            "width": 2000,
            "height": 3000,
            "url": "https://www.pexels.com/photo/new",
            "photographer": self.photographer.id,
            "avg_color": "#ffffff",
            "src_original": "https://images.pexels.com/photos/123456/pexels-photo-123456.jpeg",
            "alt": "New photo alt",
        }
        response = self.client.post("/api/photos", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Photo.objects.count(), 2)

    def test_admin_can_update_photo(self):
        self.client.force_authenticate(user=self.admin_user)
        payload = {"alt": "Updated alt"}
        response = self.client.patch(
            f"/api/photos/{self.photo.id}", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.photo.refresh_from_db()
        self.assertEqual(self.photo.alt, "Updated alt")

    def test_admin_can_delete_photo(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/api/photos/{self.photo.id}")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Photo.objects.count(), 0)

    def test_admin_can_list_photos(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get("/api/photos")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    # Regular user tests
    def test_regular_user_can_list_photos(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get("/api/photos")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_can_search_photos(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get("/api/photos?search=lake")  # alt text
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_can_search_photos(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get("/api/photos?search=bob")  # photographer name
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_can_filter_photos(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get(
            "/api/photos?photographer_id=1"
        )  # pk id not pexels id
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_can_filter_photos_photographer_pexels_id(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get("/api/photos?photographer__pexels_id=12345")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_regular_user_cannot_create_photo(self):
        self.client.force_authenticate(user=self.general_user)
        payload = {
            "pexels_id": 2,
            "width": 2000,
            "height": 3000,
            "url": "https://www.pexels.com/photo/new",
            "photographer": self.photographer.id,
            "avg_color": "#ffffff",
            "src_original": "https://images.pexels.com/photos/123456/pexels-photo-123456.jpeg",
            "alt": "New photo alt",
        }
        response = self.client.post("/api/photos", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("detail", response.data)
        self.assertEqual(
            response.data.get("detail"),
            "You do not have permission to perform this action.",
        )

    def test_regular_user_cannot_update_photo(self):
        self.client.force_authenticate(user=self.general_user)
        payload = {"alt": "Hacked alt"}
        response = self.client.patch(
            f"/api/photos/{self.photo.id}", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("detail", response.data)
        self.assertEqual(
            response.data.get("detail"),
            "You do not have permission to perform this action.",
        )

    def test_regular_user_cannot_delete_photo(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.delete(f"/api/photos/{self.photo.id}")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("detail", response.data)
        self.assertEqual(
            response.data.get("detail"),
            "You do not have permission to perform this action.",
        )

    def test_regular_user_list_with_fields_param(self):
        self.client.force_authenticate(user=self.general_user)
        response = self.client.get("/api/photos?fields=id,src_original,alt")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        self.assertIn("id", results[0])
        self.assertIn("src_original", results[0])
        self.assertIn("alt", results[0])
        self.assertNotIn("photographer", results[0])
        self.assertNotIn("photographer_url", results[0])

    # Unauthenticated access tests

    def test_cannot_access_photos_list(self):
        response = self.client.get("/api/photos")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data.get("detail"), "Authentication credentials were not provided."
        )

    def test_no_token_cannot_create_photo(self):
        payload = {
            "pexels_id": 3,
            "width": 1920,
            "height": 1080,
            "url": "https://www.pexels.com/photo/unauth",
            "photographer": self.photographer.id,
            "avg_color": "#abcdef",
            "src_original": "https://images.pexels.com/photos/654321/pexels-photo-654321.jpeg",
            "alt": "Unauthenticated photo",
        }
        response = self.client.post("/api/photos", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data.get("detail"), "Authentication credentials were not provided."
        )

    def test_no_token_cannot_update_photo(self):
        payload = {"alt": "No token update"}
        response = self.client.patch(
            f"/api/photos/{self.photo.id}", payload, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data.get("detail"), "Authentication credentials were not provided."
        )

    def test_no_token_cannot_delete_photo(self):
        response = self.client.delete(f"/api/photos/{self.photo.id}")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data.get("detail"), "Authentication credentials were not provided."
        )
