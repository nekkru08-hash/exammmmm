from django import forms
from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'program', 'image', 'price', 'months', 'is_open']
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'program': 'Программа (каждая тема с новой строки)',
            'image': 'Картинка',
            'price': 'Цена в месяц (сомони)',
            'months': 'Сколько месяцев',
            'is_open': 'Набор открыт',
        }

    # название — минимум 5 символов
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 5:
            raise forms.ValidationError('Название — минимум 5 символов')
        return title

    # цена — больше 0
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price <= 0:
            raise forms.ValidationError('Цена должна быть больше 0')
        return price

    # месяцы — от 1 до 24
    def clean_months(self):
        months = self.cleaned_data.get('months')
        if months < 1 or months > 24:
            raise forms.ValidationError('Срок — от 1 до 24 месяцев')
        return months

