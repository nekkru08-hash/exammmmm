from django.contrib.auth.backends import ModelBackend
from .models import User


class EmailOrUsername(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        # 1. есть @ — ищем по почте (большие/маленькие буквы не важны)
        if '@' in username:
            user = User.objects.filter(email__iexact=username).first()
        # 2. нет @ — ищем по логину
        else:
            user = User.objects.filter(username=username).first()

        # 3. нашли, пароль верный и аккаунт активен — пускаем
        if user and user.check_password(password) and user.is_active:
            return user
        # 4. иначе — не пускаем
        return None