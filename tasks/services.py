"""Service helpers for task transitions and logs."""
from tasks.models import Task, TaskHistory


def log_task_status(task: Task, status: str, message: str = '') -> TaskHistory:
    return TaskHistory.objects.create(task=task, status=status, message=message)