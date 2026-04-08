from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class AuthTests(APITestCase):
    def test_register_and_login(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'username': 'alice',
                'email': 'alice@example.com',
                'password': 'StrongPass123',
                'role': 'user',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.post(
            '/api/auth/login/', {'username': 'alice', 'password': 'StrongPass123'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data['tokens'])


class UserRoleTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='admin', password='AdminPass123', role='admin')

    def test_admin_can_list_users(self):
        token = self.client.post('/api/auth/login/', {'username': 'admin', 'password': 'AdminPass123'}, format='json').data['tokens']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
