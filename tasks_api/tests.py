from unittest.mock import patch

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from tasks_api.models import TaskSubmission


class TaskApiSecurityAndFlowTest(APITestCase):

    def setUp(self):
        self.process_url = reverse("process-task")

        self.user_a = User.objects.create_user(username="Odils", password="Flash123!")
        self.token_a = Token.objects.create(user=self.user_a)

        self.user_b = User.objects.create_user(username="Allen", password="Barry123!")
        self.token_b = Token.objects.create(user=self.user_b)


    def auth_as(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")


    def test_that_unauthenticated_request_gets_rejected(self):
        response = self.client.post(
            self.process_url, {"email" : "ejeh@gmail.com", "message": "Hello Odils"}
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


    # def test_that_invalid_input_returns_400_status_code(self):
    #     self.auth_as(self.token_a)
    #
    #     response = self.client.post(
    #         self.process_url, {"email": "not-an-email", "message": "   "}
    #     )
    #
    #     self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    #
    #
    # @patch("tasks_api.views.process_message_task.delay")
    # def test_that_successful_task_submission_and_owner_status_check(self, mock_delay):
    #     self.auth_as(self.token_a)
    #
    #     response = self.client.post(
    #         self.process_url,
    #         {"email": "user@example.com", "message": "Synthetic test payload"},
    #     )
    #
    #     self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
    #
    #     task_id = response.data["task_id"]
    #     mock_delay.assert_called_once_with(task_id)
    #
    #     status_url = reverse("task-status", kwargs={"task_id": task_id})
    #     status_response = self.client.get(status_url)
    #
    #     self.assertEqual(status_response.status_code, status.HTTP_200_OK)
    #     self.assertEqual(status_response.data["task_id"], task_id)
    #
    #
    #
    # def test_that_second_user_cannot_access_another_users_task(self):
    #     task = TaskSubmission.objects.create(
    #         owner=self.user_a,
    #         email="allen@example.com",
    #         message="Private message",
    #     )
    #
    #     self.auth_as(self.token_b)
    #     status_url = reverse("task-status", kwargs={"task_id": str(task.task_id)})
    #     response = self.client.get(status_url)
    #
    #     self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)