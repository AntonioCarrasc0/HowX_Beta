from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class RegistrationTests(APITestCase):
    def test_can_register_user(self):
        url = reverse("users:register")
        payload = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "supersecure123",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        user = User.objects.first()
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@example.com")
