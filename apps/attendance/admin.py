from django.contrib import admin, messages

# Register your models here.
from django.contrib import admin
from .models import Attendance

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'date', 'status')
    list_filter = ('course', 'date', 'status')

from .models import TeacherAttendance, CourseAssignmentRequest, AdminNotification

@admin.register(TeacherAttendance)
class TeacherAttendanceAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'date', 'status')
    list_filter = ('date', 'status')
    search_fields = ('teacher__user__username',)

@admin.register(CourseAssignmentRequest)
class CourseAssignmentRequestAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'created_at', 'processed', 'assign_link')
    list_filter = ('processed', 'created_at')
    search_fields = ('teacher__user__username', 'note')
    actions = ['assign_first_available_course', 'mark_processed']

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<int:request_id>/assign/', self.admin_site.admin_view(self.assign_course_view), name='attendance_assign_course'),
            path('courses-search/', self.admin_site.admin_view(self.course_search_view), name='attendance_course_search'),
        ]
        return custom_urls + urls

    def course_search_view(self, request):
        """Simple JSON search endpoint for available courses (used by admin assign UI)."""
        from django.http import JsonResponse
        q = request.GET.get('q', '').strip()
        from apps.courses.models import Course
        qs = Course.objects.filter(instructor__isnull=True)
        if q:
            qs = qs.filter(name__icontains=q)
        results = list(qs.order_by('name').values('id', 'name', 'shift')[:30])
        return JsonResponse({'results': results})

    def assign_link(self, obj):
        from django.urls import reverse
        from django.utils.html import format_html
        url = reverse('admin:attendance_assign_course', args=[obj.id])
        return format_html('<a class="button" href="{}">Assign</a>', url)
    assign_link.short_description = 'Assign'

    def assign_course_view(self, request, request_id):
        from django.shortcuts import render, redirect
        from django.urls import reverse
        from apps.courses.models import Course
        req = CourseAssignmentRequest.objects.get(id=request_id)
        if request.method == 'POST':
            course_id = request.POST.get('course')
            try:
                course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                self.message_user(request, 'Invalid course selected', level=messages.ERROR)
                return redirect(reverse('admin:attendance_courseassignmentrequest_changelist'))
            course.instructor = req.teacher.user
            course.save()
            req.processed = True
            req.save()
            AdminNotification.objects.create(subject='Assignment processed', message=f'Assigned {req.teacher.user.username} to {course.name}')
            self.message_user(request, f'Assigned {req.teacher.user.username} to {course.name}')
            return redirect(reverse('admin:attendance_courseassignmentrequest_changelist'))
        courses = Course.objects.filter(instructor__isnull=True)
        return render(request, 'admin/attendance/assign_course.html', {'request_obj': req, 'courses': courses})

    def assign_first_available_course(self, request, queryset):
        from apps.courses.models import Course
        assigned = 0
        for req in queryset:
            if req.processed:
                continue
            course = Course.objects.filter(instructor__isnull=True).first()
            if not course:
                self.message_user(request, 'No available courses for assignment', level=messages.WARNING)
                break
            course.instructor = req.teacher.user
            course.save()
            req.processed = True
            req.save()
            assigned += 1
            # record admin notification
            AdminNotification.objects.create(subject='Assignment processed', message=f'Assigned {req.teacher.user.username} to {course.name}')
        self.message_user(request, f'Assigned {assigned} teachers')
    assign_first_available_course.short_description = 'Assign first available course to selected requests'

    def mark_processed(self, request, queryset):
        updated = queryset.update(processed=True)
        self.message_user(request, f'Marked {updated} requests as processed')
    mark_processed.short_description = 'Mark selected requests as processed'

@admin.register(AdminNotification)
class AdminNotificationAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('subject', 'message')
