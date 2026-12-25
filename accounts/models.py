from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOISER = [
        ('student', 'Студент'),
        ('teacher', 'Преподаватель'),
        ('admin', 'Администрация'),
    ]
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOISER, default='student')
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField( blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)

    def __str__(self):
        return f'{self.email}--{self.phone}--{self.role}'


