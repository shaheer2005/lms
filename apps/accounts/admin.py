from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, StudentProfile


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_id', 'course', 'registration_date')

    def save_model(self, request, obj, form, change):
        if obj.course:
            count = obj.course.students.count()
            if count >= obj.course.max_students:
                from django.core.exceptions import ValidationError
                raise ValidationError("This course already has 20 students.")
        super().save_model(request, obj, form, change)

from .models import TeacherProfile

@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_ta', 'joining_date')
    list_filter = ('is_ta',)
    search_fields = ('user__username',)

from .models import SeedAudit

@admin.register(SeedAudit)
class SeedAuditAdmin(admin.ModelAdmin):
    list_display = ('run_at', 'initiated_by', 'num_teachers', 'num_students', 'num_courses', 'succeeded')
    list_filter = ('succeeded',)
    search_fields = ('initiated_by', 'message')
    readonly_fields = ('run_at',)
    ordering = ('-run_at',)
