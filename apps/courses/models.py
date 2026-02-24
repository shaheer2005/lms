from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Course(models.Model):
    SHIFT_CHOICES = (
        ('MORNING', 'Morning'),
        ('EVENING', 'Evening'),
    )

    name = models.CharField(max_length=100)
    shift = models.CharField(max_length=10, choices=SHIFT_CHOICES)
    max_students = models.PositiveIntegerField(default=20)

    instructor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='instructor_courses'
    )

    ta = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ta_courses'
    )

    def __str__(self):
        return f"{self.name} ({self.shift})"
from django.db import models

class Subject(models.Model):
    name = models.CharField(max_length=100)
    course = models.ForeignKey(
        "Course",
        on_delete=models.CASCADE,
        related_name="subjects"
    )

    def __str__(self):
        return f"{self.name} ({self.course.name})"
