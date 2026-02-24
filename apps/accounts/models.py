from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('TEACHER', 'Teacher'),
        ('TA', 'Teaching Assistant'),
        ('STUDENT', 'Student'),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    must_change_password = models.BooleanField(default=False, help_text='If True, user will be forced to change password on next login')


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    student_id = models.CharField(max_length=20, unique=True)

    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students'
    )

    registration_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.student_id})"

    def clean(self):
        # Only run checks if a user is selected
        if self.user_id:  # use user_id to avoid triggering RelatedObjectDoesNotExist
            if self.user.role != 'STUDENT':
                raise ValidationError("Selected user is not a student.")

        # Course capacity check
        if self.course_id:  # use course_id to avoid triggering RelatedObjectDoesNotExist
            count = self.course.students.exclude(id=self.id).count()
            if count >= self.course.max_students:
                raise ValidationError("This course already has 20 students.")


class TeacherProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_ta = models.BooleanField(default=False)  # False = Instructor, True = TA
    joining_date = models.DateField(auto_now_add=True)

    def __str__(self):
        role = "TA" if self.is_ta else "Instructor"
        return f"{self.user.username} ({role})"


class SeedAudit(models.Model):
    """Record of destructive seed runs for audit and admin visibility."""
    initiated_by = models.CharField(max_length=150, blank=True, null=True)
    run_at = models.DateTimeField(auto_now_add=True)
    num_teachers = models.PositiveIntegerField(default=0)
    num_students = models.PositiveIntegerField(default=0)
    num_courses = models.PositiveIntegerField(default=0)
    options = models.TextField(blank=True)  # e.g. JSON or simple string of flags
    csv_path = models.CharField(max_length=255, blank=True)
    succeeded = models.BooleanField(default=True)
    message = models.TextField(blank=True)

    class Meta:
        ordering = ['-run_at']

    def __str__(self):
        return f"SeedAudit at {self.run_at.isoformat()} by {self.initiated_by or 'management'}"
