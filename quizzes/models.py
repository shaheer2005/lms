from django.db import models
from apps.accounts.models import TeacherProfile, StudentProfile
from apps.courses.models import Subject, Course

class Quiz(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, null=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True)
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=200, default="", blank=True)
    total_marks = models.PositiveIntegerField(default=0)
    time_limit = models.PositiveIntegerField(help_text="Time in minutes", default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    text = models.TextField(default="", blank=True)
    option_a = models.CharField(max_length=200, default="", blank=True)
    option_b = models.CharField(max_length=200, default="", blank=True)
    option_c = models.CharField(max_length=200, default="", blank=True)
    option_d = models.CharField(max_length=200, default="", blank=True)
    correct_option = models.CharField(
        max_length=1,
        choices=[
            ("A", "A"),
            ("B", "B"),
            ("C", "C"),
            ("D", "D"),
        ],
        default="A",
    )

    def __init__(self, *args, **kwargs):
        # Accept legacy kwargs used by older tests and code
        if 'question' in kwargs:
            kwargs['text'] = kwargs.pop('question')
        if 'correct_answer' in kwargs:
            kwargs['correct_option'] = kwargs.pop('correct_answer')
        super().__init__(*args, **kwargs)

    def __str__(self):
        return self.text[:50]


class QuizAttempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    score = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("quiz", "student")

    def __str__(self):
        return f"{self.student} - {self.quiz}"
