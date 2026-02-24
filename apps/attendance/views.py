from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from datetime import date
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.urls import reverse


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'

from apps.accounts.models import TeacherProfile, StudentProfile
from apps.courses.models import Course
from .models import Attendance, TeacherAttendance

@login_required
def mark_attendance(request):
    # Ensure the user is a teacher (don't raise DoesNotExist)
    if not hasattr(request.user, 'teacherprofile'):
        return HttpResponseForbidden("Teachers only")

    course = Course.objects.filter(instructor=request.user).first()

    if not course:
        # Log an admin notification so staff can see requests and track frequent hits
        from .models import AdminNotification
        AdminNotification.objects.create(
            subject='Teacher accessed attendance without course',
            message=f'Teacher {request.user.username} accessed attendance page but has no assigned course.'
        )

        # Show a friendly page instead of raising PermissionDenied so teachers
        # without an assigned course get a helpful message and next steps.
        return render(request, 'attendance/no_course.html', {'message': 'You currently have no assigned course. You can request assignment using the button below.'})
    students = StudentProfile.objects.filter(course=course)
    today = date.today()

    if request.method == 'POST':
        if 'cancel_lecture' in request.POST:
            for student in students:
                Attendance.objects.update_or_create(
                    student=student,
                    course=course,
                    date=today,
                    defaults={'is_cancelled': True, 'status': False}
                )
            if _is_ajax(request):
                return JsonResponse({'success': True, 'message': 'Lecture cancelled', 'redirect': reverse('teacher_dashboard')})
            return redirect('teacher_dashboard')

        for student in students:
            status = request.POST.get(str(student.id)) == 'on'
            Attendance.objects.update_or_create(
                student=student,
                course=course,
                date=today,
                defaults={'status': status, 'is_cancelled': False}
            )
        if _is_ajax(request):
            return JsonResponse({'success': True, 'message': 'Attendance saved', 'redirect': reverse('teacher_dashboard')})
        return redirect('teacher_dashboard')

    return render(request, 'dashboard/mark_attendance.html', {
        'students': students,
        'course': course,
        'date': today
    })


@require_POST
@login_required
def request_course_assignment(request):
    if not hasattr(request.user, 'teacherprofile'):
        return HttpResponseForbidden('Teachers only')

    note = request.POST.get('note', '').strip()
    teacher = request.user.teacherprofile

    from .models import CourseAssignmentRequest, AdminNotification

    req = CourseAssignmentRequest.objects.create(teacher=teacher, note=note)

    AdminNotification.objects.create(
        subject='Course assignment request',
        message=f'Teacher {request.user.username} requested a course assignment. Note: {note}'
    )

    if _is_ajax(request):
        return JsonResponse({'success': True, 'message': 'Assignment request submitted'})

    messages.success(request, 'Assignment request submitted')
    return redirect('teacher_dashboard')


@login_required
def mark_teacher_attendance(request):
    # Admin-only
    if not request.user.is_staff:
        return HttpResponseForbidden('Admins only')

    from apps.accounts.models import TeacherProfile

    teachers = TeacherProfile.objects.select_related('user').all()
    today = date.today()

    if request.method == 'POST':
        for t in teachers:
            status = request.POST.get(str(t.id)) == 'on'
            TeacherAttendance.objects.update_or_create(
                teacher=t,
                date=today,
                defaults={'status': status}
            )
        return redirect('mark_teacher_attendance')

    # Load existing records for today
    records = {ta.teacher_id: ta.status for ta in TeacherAttendance.objects.filter(date=today)}
    present_ids = [tid for tid, status in records.items() if status]

    return render(request, 'attendance/mark_teacher_attendance.html', {
        'teachers': teachers,
        'records': records,
        'present_ids': present_ids,
        'date': today,
    })


from django.db.models import Count, Q

@login_required
def student_attendance(request):
    # 🔒 Student-only
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile

    records = Attendance.objects.filter(student=student)

    summary = []

    courses = records.values_list("course", flat=True).distinct()

    for course_id in courses:
        course_records = records.filter(course_id=course_id)

        total = course_records.count()
        present = course_records.filter(status=True).count()
        absent = course_records.filter(status=False).count()

        percentage = (present / total) * 100 if total > 0 else 0

        summary.append({
            "course": course_records.first().course.name,
            "total": total,
            "present": present,
            "absent": absent,
            "percentage": round(percentage, 2),
            "shortage": percentage < 75,
        })

    return render(
        request,
        "attendance/student_attendance.html",
        {
            "records": records,
            "summary": summary,
        },
    )


@login_required
def student_attendance_data(request):
    # Returns recent attendance as JSON for charting
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile

    # Recent distinct dates (last 12)
    dates_qs = Attendance.objects.filter(student=student).values_list('date', flat=True).distinct().order_by('-date')[:12]
    dates = list(reversed(list(dates_qs)))
    labels = [d.strftime('%Y-%m-%d') for d in dates]

    courses = []
    course_ids = Attendance.objects.filter(student=student).values_list('course', flat=True).distinct()
    for c in Course.objects.filter(id__in=course_ids):
        data = []
        for dt in dates:
            rec = Attendance.objects.filter(student=student, course=c, date=dt).first()
            # Treat cancelled lectures as absent (0)
            data.append(1 if (rec and rec.status and not rec.is_cancelled) else 0)
        courses.append({
            'course': c.name,
            'data': data
        })

    return JsonResponse({'labels': labels, 'courses': courses})
