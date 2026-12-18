from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

class TaskApiSecurityAndFlowTest(APITestCase):

    def setUp(self):
        self.process_url = reverse("process-task")


    def auth_as(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_that_unauthenticated_request_gets_rejected(self):
        response = self.client.post(
            self.process_url, {"email" : "ejeh@gmail.com", "message": "Hello Odils"}
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)