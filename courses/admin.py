from django.contrib import admin

from .models import Course, StudyGroup, Enrollment, Payment

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title','price', 'months', 'is_open']
    list_filter = ['is_open']
    search_fields = ['title']

@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ['teacher', 'course','name', 'days', 'time', 'room', 'start_date', 'end_date', 'max_students']
    list_filter = ['course', 'teacher']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course','group', 'status']
    list_filter = ['status', 'course']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['enrollment', 'amount', 'paid_at']
    list_filter = ['paid_at']

