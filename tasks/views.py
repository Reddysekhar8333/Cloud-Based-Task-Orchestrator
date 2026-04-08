"""ViewSets for task orchestration API."""
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from tasks.models import Task, TaskHistory
from tasks.permissions import IsOwnerOrAdmin
from tasks.serializers import TaskHistorySerializer, TaskSerializer
from tasks.services import log_task_status
from tasks.tasks import execute_task


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    filterset_fields = ('status', 'priority')
    search_fields = ('title', 'description')
    ordering_fields = ('scheduled_time', 'priority', 'created_at')

    def get_queryset(self):
        qs = Task.objects.select_related('owner').prefetch_related('history')
        if self.request.user.is_admin_role:
            return qs
        return qs.filter(owner=self.request.user)

    def perform_create(self, serializer):
        task = serializer.save(owner=self.request.user)
        log_task_status(task, Task.Status.PENDING, 'Task created and waiting for schedule.')
        eta = task.scheduled_time if task.scheduled_time > timezone.now() else None
        execute_task.apply_async(args=[task.id], eta=eta)

    def perform_update(self, serializer):
        task = serializer.save()
        log_task_status(task, task.status, 'Task updated by user.')

    def perform_destroy(self, instance):
        log_task_status(instance, instance.status, 'Task deleted.')
        super().perform_destroy(instance)

    @action(detail=True, methods=['post'])
    def trigger(self, request, pk=None):
        task = self.get_object()
        execute_task.delay(task.id)
        log_task_status(task, task.status, 'Task triggered manually.')
        return Response({'detail': 'Task enqueued successfully.'}, status=status.HTTP_202_ACCEPTED)


class TaskHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TaskHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ('task', 'status')

    def get_queryset(self):
        qs = TaskHistory.objects.select_related('task', 'task__owner')
        if self.request.user.is_admin_role:
            return qs
        return qs.filter(task__owner=self.request.user)