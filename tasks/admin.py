from django.contrib import admin

from tasks.models import Task, TaskHistory

admin.site.register(Task)
admin.site.register(TaskHistory)
