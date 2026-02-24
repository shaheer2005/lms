from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from apps.accounts.models import StudentProfile

User = settings.AUTH_USER_MODEL


class StudentFee(models.Model):
    student = models.OneToOneField(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="fee"
    )
    total_fee = models.PositiveIntegerField()
    paid_amount = models.PositiveIntegerField(default=0)

    @property
    def pending_amount(self):
        return self.total_fee - self.paid_amount

    def __str__(self):
        return f"{self.student} - Pending: {self.pending_amount}"


class Payment(models.Model):
    PAYMENT_METHODS = (
        ("cash", "Cash"),
        ("online", "Online"),
    )

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
    )

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="payments"
    )
    amount = models.PositiveIntegerField()
    method = models.CharField(max_length=10, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - {self.amount} ({self.status})"


class ScholarshipApplication(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    )

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="scholarships"
    )
    reason = models.TextField()
    discount_percentage = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")

    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_scholarships"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student} - {self.status}"
