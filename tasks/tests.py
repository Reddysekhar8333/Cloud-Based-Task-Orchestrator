from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class TaskWorkflowTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='worker', password='WorkerPass123', role='user')
        login_response = self.client.post('/api/auth/login/', {'username': 'worker', 'password': 'WorkerPass123'}, format='json')
        token = login_response.data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_create_task(self):
        response = self.client.post(
            '/api/tasks/',
            {
                'title': 'Run ETL',
                'description': 'Run daily ETL pipeline',
                'scheduled_time': (timezone.now() + timedelta(minutes=5)).isoformat(),
                'priority': 1,
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'pending')

    def test_filter_tasks(self):
        create = self.client.post(
            '/api/tasks/',
            {
                'title': 'Backup',
                'description': 'backup data',
                'scheduled_time': (timezone.now() + timedelta(minutes=10)).isoformat(),
                'priority': 2,
            },
            format='json',
        )
        self.assertEqual(create.status_code, status.HTTP_201_CREATED)
        response = self.client.get('/api/tasks/?status=pending')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data['count'], 1)
