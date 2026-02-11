from django.db import models
from django.contrib.auth.models import AbstractUser
from main.models import Group


class User(AbstractUser):
    class ROLE(models.TextChoices):
        ADMIN = 'Admin', 'Admin'
        TEACHER = 'Teacher', 'Teacher'
        STUDENT = 'Student','Student'

    role = models.CharField( max_length=20, choices=ROLE.choices, default=ROLE.STUDENT[0])
    groups = models.ManyToManyField(Group, blank=True, null=True)
    is_active = models.BooleanField( default=True)

    def __str__(self):
        return f"{self.username}({self.role})"



