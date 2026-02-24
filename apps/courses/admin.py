from django.contrib import admin
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from .models import Course

User = get_user_model()

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'shift', 'max_students', 'instructor', 'ta')
    list_filter = ('shift', 'name')
    actions = ['run_reset_seed']

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name in ['instructor', 'ta']:
            kwargs['queryset'] = User.objects.filter(role='TEACHER')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if obj.instructor and obj.ta and obj.instructor == obj.ta:
            raise ValidationError("Instructor and TA cannot be the same person.")
        super().save_model(request, obj, form, change)

    def run_reset_seed(self, request, queryset):
        """Admin action to re-run the reset_seed_it_center management command with confirmation."""
        from django.shortcuts import render, redirect
        from django.core.management import call_command
        from django.contrib import messages

        # Only proceed if the confirmation POST parameter is present
        if request.POST.get('confirm'):
            try:
                # Pass the initiating admin username so audit records link back
                call_command('reset_seed_it_center', '--force', f"--initiated-by={request.user.username}")
                messages.success(request, 'Reset and seed command executed successfully.')
            except Exception as e:
                messages.error(request, f'Error running reset seed: {e}')
            return None

        # Render confirmation page
        return render(request, 'admin/reset_seed_confirm.html', context={
            'title': 'Confirm reset & seed',
            'queryset': queryset,
            'action_checkbox_name': admin.helpers.ACTION_CHECKBOX_NAME,
        })
    run_reset_seed.short_description = 'Reset and seed the IT center (dangerous)'

from django.contrib import admin
from .models import Subject

admin.site.register(Subject)
