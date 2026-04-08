"""Celery tasks for asynchronous task execution."""
import random
import time

from celery import shared_task
from django.db import transaction

from tasks.models import Task
from tasks.services import log_task_status


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def execute_task(self, task_id: int):
    with transaction.atomic():
        task = Task.objects.select_for_update().get(id=task_id)
        if task.status != Task.Status.PENDING:
            return f'Task {task.id} already processed.'
        task.status = Task.Status.RUNNING
        task.save(update_fields=['status', 'updated_at'])
        log_task_status(task, Task.Status.RUNNING, 'Task execution started.')

    # Simulate business workflow orchestration.
    time.sleep(1)

    with transaction.atomic():
        task = Task.objects.select_for_update().get(id=task_id)
        if random.choice([True, True, True, False]):
            task.status = Task.Status.COMPLETED
            message = 'Task finished successfully.'
        else:
            task.status = Task.Status.FAILED
            message = 'Task failed during execution.'
        task.save(update_fields=['status', 'updated_at'])
        log_task_status(task, task.status, message)

    return message