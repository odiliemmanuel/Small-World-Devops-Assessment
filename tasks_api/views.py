from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from tasks_api.models import TaskSubmission
from tasks_api.serializers import TaskCreateSerializer, TaskStatusSerializer
from tasks_api.tasks import process_message_task


class ProcessTaskView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = TaskCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submission = serializer.save(owner=request.user)
        process_message_task.delay(str(submission.task_id))

        return Response(
            {"task_id": str(submission.task_id), "status": submission.status},
                  status=status.HTTP_202_ACCEPTED
        )




class TaskStatusView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, task_id):

        submission = get_object_or_404(
            TaskSubmission, task_id=task_id, owner=request.user
        )
        serializer = TaskStatusSerializer(submission)

        return Response(serializer.data, status=status.HTTP_200_OK)