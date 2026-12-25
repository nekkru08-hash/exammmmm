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


class EmailCode(models.Model):
    PURPOSE_CHOISE = [
        ('verify', 'Подтверждение почты'),
        ('reset', 'Сброс пароля'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOISE)
     
    def __str__(self):
        return f'{self.user.email} -- {self.code}'

