from django import forms
from .models import User


class ProfileForm(forms.ModelForm):
    class Meta:
        # по какой модели делаем форму
        model = User
        # какие поля показать
        fields = ['first_name', 'last_name', 'phone', 'avatar', 'bio']
        # подписи полей по-русски
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'phone': 'Телефон',
            'avatar': 'Аватар',
            'bio': 'О себе',
        }

    # проверка телефона
    def clean_phone(self):
        # 1. берём, что ввёл человек
        phone = self.cleaned_data.get('phone')
        # 2. пусто — можно (телефон необязательный)
        if phone == '':
            return phone
        # 3. не начинается с +992 или длина не 13 — ошибка
        if not phone.startswith('+992') or len(phone) != 13:
            raise forms.ValidationError('Телефон в формате +992XXXXXXXXX')
        # 4. всё хорошо — возвращаем
        return phone
