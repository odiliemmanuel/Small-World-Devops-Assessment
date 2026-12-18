from rest_framework import serializers

from tasks_api.models import TaskSubmission


class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskSubmission
        fields = ["task_id", "email", "message", "status", "created_at"]
        read_only_fields = ["task_id", "status", "created_at"]

    def validate_message(self, message):
        if not message.strip():
            raise serializers.ValidationError("Message cannot be empty or whitespace")

        return message.strip()



class TaskStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskSubmission
        fields = ["task_id", "email", "status", "result", "created_at", "updated_at"]