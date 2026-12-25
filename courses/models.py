from django.db import models
from django.conf import settings
from django.db.models import Sum



class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    program = models.TextField()
    image = models.ImageField(upload_to='courses/', blank=True)
    price = models.PositiveIntegerField()
    months = models.PositiveSmallIntegerField()
    is_open = models.BooleanField(default=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.title}--{self.is_open}--{self.price}--{self.months}'
    
    def full_price(self):
        return self.months * self.price 

class StudyGroup(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='groups')
    name = models.CharField(max_length=30, unique=True)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='teaching_groups')
    days = models.CharField(max_length=50)
    time = models.TimeField()
    room = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField()
    max_students = models.PositiveSmallIntegerField()

    def __str__(self):
        return f'{self.course.title}--{self.name}'  

    def student_count(self):
        return self.enrollments.filter(status = 'studying')

    def places_left(self):
        return self.max_students - self.student_count()


class Enrollment(models.Model):   
    STATUS_CHOISE = [
        ('pending','Заявка'),
        ('studying','Учится'),
        ('finished','Завершил'),
        ('cancelled','Отменена'),
    ]
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    group = models.ForeignKey(StudyGroup, on_delete=models.SET_NULL, null=True, blank=True, related_name='enrollments')
    status= models.CharField(max_length=10, choices=STATUS_CHOISE, default='pending')
    final_score = models.PositiveSmallIntegerField(null=True, blank=True)
    finished_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.student.username}-- {self.course.title}'

    def paid_total(self):
        result = self.payments.aggregate(total = Sum('amount'))
        return result['total'] or 0
        
    def debt(self):
        return self.course.full_price() - self.paid_total()


class Payment(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='payments')
    amount = models.PositiveIntegerField()
    paid_at = models.DateField()
    note = models.CharField(max_length=200, blank=True)


    def __str__(self):
        return f'{self.enrollment}--{self.amount}--{self.paid_at}'
        