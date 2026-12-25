from django.contrib import admin
from .models import Lesson, Assigment



@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['group', 'title', 'date', 'file', 'link']
    list_filter = ['group', 'date']



@admin.register(Assigment)
class AssigmentAdmin(admin.ModelAdmin):
    list_display = ['lesson','title','deadline','max_score']
    list_filter = ['deadline','max_score',]