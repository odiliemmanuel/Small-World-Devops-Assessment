import time

from celery import shared_task

from tasks_api.models import TaskSubmission


@shared_task
def process_message_task(task_id_str):
    try:
        submission = TaskSubmission.objects.get(task_id_str=task_id_str)
    except TaskSubmission.DoesNotExist:
        return

    submission.status = TaskSubmission.STATUS_PROCESSING
    submission.save(update_fields=["status", "updated_at"])

    time.sleep(2)

    submission.status = TaskSubmission.STATUS_COMPLETED
    submission.result = f"Processed message ({len(submission.message)} chars) for {submission.email}"
    submission.save(update_fields=["status", "result", "updated_at"])