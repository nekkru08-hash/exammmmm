from django.db import models
from courses.models import StudyGroup

class Lesson(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField()
    file = models.FileField(upload_to='lessons/', blank=True)
    link = models.URLField(blank=True)


    def __str__(self):
        return f'{self.group.name} -- {self.title}'

class Assigment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assigments')
    title = models.CharField(max_length=200)
    text = models.TextField()
    deadline = models.DateField()
    max_score = models.PositiveSmallIntegerField()

    def __str__(self):
        return f'{self.lesson.title}--{self.title}--{self.deadline}'