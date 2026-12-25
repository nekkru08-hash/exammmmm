from django.contrib import admin
from .models import Lesson, Assignment, Submission, Attendance, Task



@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['group', 'title', 'date', 'file', 'link']
    list_filter = ['group', 'date']



@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['lesson','title','deadline','max_score']
    list_filter = ['deadline']


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'student', 'file', 'status', 'score']
    list_filter = ['status']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['lesson', 'student', 'status']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['owner', 'title', 'date','priorety','is_done']
    list_filter = ['priorety']