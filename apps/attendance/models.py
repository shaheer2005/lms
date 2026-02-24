from django.db import models
from apps.accounts.models import StudentProfile
from apps.courses.models import Course

class Attendance(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.BooleanField(default=False)  # Present / Absent
    is_cancelled = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'course', 'date')

    def __str__(self):
        return f"{self.student} - {self.date}"


class TeacherAttendance(models.Model):
    teacher = models.ForeignKey('accounts.TeacherProfile', on_delete=models.CASCADE)
    date = models.DateField()
    status = models.BooleanField(default=False)  # Present / Absent

    class Meta:
        unique_together = ('teacher', 'date')

    def __str__(self):
        return f"{self.teacher} - {self.date} ({'Present' if self.status else 'Absent'})"


class CourseAssignmentRequest(models.Model):
    teacher = models.ForeignKey('accounts.TeacherProfile', on_delete=models.CASCADE)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    def __str__(self):
        return f"Assignment request by {self.teacher.user.username} at {self.created_at.isoformat()}"


class AdminNotification(models.Model):
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.subject} - {self.created_at.isoformat()}"

