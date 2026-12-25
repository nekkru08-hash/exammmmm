from django.db import models
from courses.models import StudyGroup
from django.conf import settings

class Lesson(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='lessons/', blank=True)
    link = models.URLField(blank=True)


    def __str__(self):
        return f'{self.group.name} -- {self.title}'

class Assignment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    text = models.TextField()
    deadline = models.DateField()
    max_score = models.PositiveSmallIntegerField()

    def __str__(self):
        return f'{self.lesson.title}--{self.title}--{self.deadline}'



class Submission(models.Model):
    STATUS_CHOISES  = [
        ('sent', 'На проверке'),
        ('accepted', 'Принято'),
        ('returned', 'На доработку'),
    ]

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    text = models.TextField(blank=True)
    file = models.FileField(upload_to='submissions/', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOISES, default='sent')
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f'{self.student.username} — {self.assignment.title}'

    def is_late(self):
        return self.updated_at.date() > self.assignment.deadline

    

class Attendance(models.Model):
    STATUS_CHOISES = [
        ('present', 'Был'),
        ('late', 'Опоздал'),
        ('absent', 'Не был'),
    ]

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='attendance')
    student  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendance')
    status = models.CharField(max_length=12, choices=STATUS_CHOISES)

    def __str__(self):
        return f'{self.student.username}--{self.lesson.title}'
    

class Task(models.Model):
    PRIORETY_CHOISEC = [
        ('low', 'Низкий'),
        ('normal', 'Обычный'),
        ('high', 'Высокий'),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=200)
    date = models.DateField()
    priorety = models.CharField(max_length=12, choices=PRIORETY_CHOISEC, default='normal')
    is_done = models.BooleanField(default=False)
    create_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f'{self.owner.username}--{self.title}'
    