from django.db import models
from apps.courses.models import Subject
from apps.accounts.models import StudentProfile

class Exam(models.Model):
    EXAM_TYPES = [
        ("quiz", "Quiz"),
        ("mid", "Mid Term"),
        ("final", "Final"),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPES)
    total_marks = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.subject.name} - {self.get_exam_type_display()}"


class StudentMark(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    obtained_marks = models.PositiveIntegerField()

    class Meta:
        unique_together = ("student", "exam")

    def __str__(self):
        return f"{self.student} - {self.exam}"
