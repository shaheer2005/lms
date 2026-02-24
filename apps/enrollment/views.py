from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from apps.courses.models import Course
from apps.accounts.models import StudentProfile
from .models import Enrollment


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


@login_required
def course_list(request):
    # Show all courses to students to enroll
    courses = Course.objects.all()
    # compute seats left
    course_data = []
    for c in courses:
        enrolled = Enrollment.objects.filter(course=c).count()
        seats_left = max(0, c.max_students - enrolled)
        course_data.append({
            'course': c,
            'seats_left': seats_left,
            'is_enrolled': Enrollment.objects.filter(course=c, student__user=request.user).exists(),
        })

    return render(request, 'enrollment/course_list.html', {'courses': course_data})


@login_required
def enroll(request, course_id):
    # Only students can enroll
    if not hasattr(request.user, 'student_profile'):
        if _is_ajax(request):
            return JsonResponse({'success': False, 'errors': ['Students only']}, status=403)
        return HttpResponseForbidden('Students only')

    student = request.user.student_profile
    course = get_object_or_404(Course, id=course_id)

    enrolled_count = Enrollment.objects.filter(course=course).count()
    seats_left = max(0, course.max_students - enrolled_count)

    if enrolled_count >= course.max_students:
        if _is_ajax(request):
            return JsonResponse({'success': False, 'errors': ['Course is full']}, status=400)
        return render(request, 'enrollment/enroll_confirm.html', {'error': 'Course is full', 'course': course})

    # Prevent duplicate
    if Enrollment.objects.filter(course=course, student=student).exists():
        if _is_ajax(request):
            return JsonResponse({'success': False, 'errors': ['Already enrolled']}, status=400)
        return redirect('course_list')

    # If POST or AJAX, proceed
    Enrollment.objects.create(student=student, course=course)
    # Keep StudentProfile.course in sync
    student.course = course
    student.save()

    if _is_ajax(request):
        return JsonResponse({'success': True, 'message': 'Enrolled successfully', 'course_id': course.id, 'seats_left': seats_left - 1})

    return render(request, 'enrollment/enroll_confirm.html', {'success': 'Enrolled successfully', 'course': course})
