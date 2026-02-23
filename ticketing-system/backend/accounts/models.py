from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'Admin', 'Admin'
        SUPPORT = 'Support', 'Support'
        USER = 'User', 'User'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    created_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_support_agents'
    )

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_support(self):
        return self.role == self.Role.SUPPORT

    @property
    def is_regular_user(self):
        return self.role == self.Role.USER
