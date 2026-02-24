from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Q
from apps.courses.models import Course, Subject
from apps.accounts.models import StudentProfile


@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    return render(request, 'admin/dashboard.html', {})


@login_required
def teacher_dashboard(request):
    """Teacher dashboard view"""
    # Get the course assigned to this teacher as instructor
    assigned_course = Course.objects.filter(instructor=request.user).first()
    
    # Get students in this course
    students = []
    if assigned_course:
        students = StudentProfile.objects.filter(course=assigned_course)
    
    # Get all courses where teacher is instructor or TA
    all_courses = Course.objects.filter(Q(instructor=request.user) | Q(ta=request.user)).distinct()
    
    # Get all subjects for those courses
    all_subjects = Subject.objects.filter(course__in=all_courses).distinct()
    
    context = {
        'assigned_course': assigned_course,
        'students': students,
        'all_courses': all_courses,
        'all_subjects': all_subjects,
    }
    
    return render(request, 'teacher/dashboard.html', context)


@login_required
def student_dashboard(request):
    """Student dashboard view"""
    return render(request, 'student/dashboard.html', {})