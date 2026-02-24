from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import StudentFee, Payment, ScholarshipApplication


@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ("student", "total_fee", "paid_amount", "pending_amount")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("student", "amount", "method", "status", "created_at")
    list_filter = ("status", "method")


@admin.register(ScholarshipApplication)
class ScholarshipAdmin(admin.ModelAdmin):
    list_display = ("student", "discount_percentage", "status", "applied_at")
    list_filter = ("status",)
    list_editable = ("status",)
    readonly_fields = ("applied_at",)
    
    fieldsets = (
        ("Scholarship Request", {
            "fields": ("student", "reason", "discount_percentage")
        }),
        ("Review", {
            "fields": ("status", "reviewed_by", "reviewed_at"),
            "classes": ("collapse",),
            "description": "Set status and review details when approving or rejecting."
        }),
        ("Metadata", {
            "fields": ("applied_at",),
            "classes": ("collapse",),
        }),
    )
    
    def get_fieldsets(self, request, obj=None):
        # Hide review fields when adding new scholarship
        if obj is None:
            return (
                ("Scholarship Request", {
                    "fields": ("student", "reason", "discount_percentage", "status")
                }),
            )
        return self.fieldsets
    
    actions = ["approve_scholarships", "reject_scholarships"]
    
    def approve_scholarships(self, request, queryset):
        updated = queryset.filter(status="pending").update(status="approved", reviewed_by=request.user)
        self.message_user(request, f"{updated} scholarship(s) approved.")
    approve_scholarships.short_description = "✓ Approve selected scholarships"
    
    def reject_scholarships(self, request, queryset):
        updated = queryset.filter(status="pending").update(status="rejected", reviewed_by=request.user)
        self.message_user(request, f"{updated} scholarship(s) rejected.")
    reject_scholarships.short_description = "✗ Reject selected scholarships"
