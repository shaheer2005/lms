from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from apps.accounts.utils import is_admin, is_teacher
from apps.attendance.models import Attendance
from marks.models import StudentMark
from apps.finance.models import ScholarshipApplication

import csv
from datetime import datetime


@login_required
def reports_index(request):
    # Redirect reports root to attendance report for now
    if not (is_admin(request.user) or is_teacher(request.user)):
        return redirect('login')
    return redirect('attendance_report')


@login_required
def attendance_report(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        return redirect('login')

    records = Attendance.objects.select_related('student__user', 'course').order_by('course__name', 'date')

    return render(request, 'reports/attendance_report.html', {
        'records': records
    })


@login_required
def marks_report(request):
    if not (is_admin(request.user) or is_teacher(request.user)):
        return redirect('login')

    marks = StudentMark.objects.select_related('student__user', 'exam__subject', 'exam')

    return render(request, 'reports/marks_report.html', {
        'marks': marks
    })


@login_required
def scholarship_report(request):
    if not is_admin(request.user):
        return redirect('login')

    scholarships = ScholarshipApplication.objects.select_related('student__user')

    return render(request, 'reports/scholarship_report.html', {
        'scholarships': scholarships
    })


@login_required
def export_attendance_csv(request):
    """Admin-only: return CSV of attendance records."""
    if not is_admin(request.user):
        return HttpResponseForbidden("Admins only")

    records = Attendance.objects.select_related('student__user', 'course').order_by('course__name', 'date')

    response = HttpResponse(content_type='text/csv')
    filename = f"attendance_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['student_username', 'course', 'date', 'status', 'is_cancelled'])

    for r in records:
        writer.writerow([
            r.student.user.username,
            r.course.name if r.course else '',
            r.date.isoformat(),
            'Present' if r.status else 'Absent',
            'Yes' if r.is_cancelled else 'No'
        ])

    return response


@login_required
def export_marks_csv(request):
    """Admin-only: return CSV of student marks."""
    if not is_admin(request.user):
        return HttpResponseForbidden("Admins only")

    marks = StudentMark.objects.select_related('student__user', 'exam__subject', 'exam').order_by('student__user__username')

    response = HttpResponse(content_type='text/csv')
    filename = f"marks_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['student_username', 'course', 'subject', 'exam_type', 'obtained_marks'])

    for m in marks:
        course = getattr(m.exam.subject.course, 'name', '') if getattr(m.exam, 'subject', None) else ''
        subject = m.exam.subject.name if getattr(m.exam, 'subject', None) else ''
        exam_type = m.exam.exam_type if getattr(m, 'exam', None) else ''
        writer.writerow([
            m.student.user.username,
            course,
            subject,
            exam_type,
            m.obtained_marks
        ])

    return response


@login_required
def export_scholarships_csv(request):
    """Admin-only: return CSV of scholarship applications."""
    if not is_admin(request.user):
        return HttpResponseForbidden("Admins only")

    scholarships = ScholarshipApplication.objects.select_related('student__user')

    response = HttpResponse(content_type='text/csv')
    filename = f"scholarships_{datetime.utcnow().strftime('%Y%m%d')}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['student_username', 'discount_percentage', 'status', 'applied_at'])

    for s in scholarships:
        writer.writerow([
            s.student.user.username,
            s.discount_percentage,
            s.status,
            s.applied_at.isoformat() if s.applied_at else ''
        ])

    return response
