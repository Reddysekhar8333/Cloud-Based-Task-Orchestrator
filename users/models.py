"""User domain models."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with role-based access support."""

    class Roles(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        USER = 'user', 'User'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.USER, db_index=True)

    @property
    def is_admin_role(self) -> bool:
        return self.role == self.Roles.ADMIN or self.is_superuser
