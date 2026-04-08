"""Serializers for tasks and task history."""
from django.utils import timezone
from rest_framework import serializers

from tasks.models import Task, TaskHistory


class TaskHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskHistory
        fields = ('id', 'task', 'status', 'message', 'created_at')
        read_only_fields = ('id', 'created_at')


class TaskSerializer(serializers.ModelSerializer):
    history = TaskHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = (
            'id',
            'owner',
            'title',
            'description',
            'status',
            'scheduled_time',
            'priority',
            'attachment',
            'created_at',
            'updated_at',
            'history',
        )
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at', 'history')

    def validate_scheduled_time(self, value):
        if value < timezone.now():
            raise serializers.ValidationError('scheduled_time must be in the future.')
        return value


class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ('status',)