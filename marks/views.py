import csv
from io import TextIOWrapper
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.auth.decorators import login_required

from django.db.models import Q
from .models import Exam, StudentMark
from apps.accounts.models import TeacherProfile, StudentProfile
from apps.courses.models import Subject


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


@login_required
def enter_marks(request):
    # 🔒 Teacher-only protection
    if not hasattr(request.user, "teacherprofile"):
        if _is_ajax(request):
            return JsonResponse({'success': False, 'errors': ['Teachers only']}, status=403)
        return HttpResponseForbidden("Teachers only")

    teacher = request.user.teacherprofile
    user = request.user

    # Get the teacher's assigned course (where they are instructor)
    from apps.courses.models import Course
    assigned_course = Course.objects.filter(instructor=user).first()
    
    # Get subjects only from the assigned course
    if assigned_course:
        subjects = Subject.objects.filter(course=assigned_course)
    else:
        subjects = Subject.objects.none()
    
    # Alternatively, if they want all subjects they teach (both as instructor and TA), use this:
    # subjects = Subject.objects.filter(Q(course__instructor=user) | Q(course__ta=user)).distinct()

    if request.method == "POST":
        # CSV upload handling
        csv_file = request.FILES.get('csv_file')
        if csv_file:
            # Need exam info (existing or create)
            exam_id = request.POST.get('exam')
            subject_id = request.POST.get('subject')
            exam_type = request.POST.get('exam_type')
            total_marks = request.POST.get('total_marks')

            # resolve or create exam same logic as single-entry
            exam = None
            if exam_id:
                try:
                    exam = Exam.objects.get(id=exam_id)
                    if exam.subject not in subjects:
                        return JsonResponse({'success': False, 'errors': ['Exam not allowed']}, status=403)
                except (Exam.DoesNotExist, ValueError):
                    exam = None

            if not exam:
                try:
                    subject = Subject.objects.get(id=subject_id)
                except (Subject.DoesNotExist, TypeError, ValueError):
                    return JsonResponse({'success': False, 'errors': ['Invalid subject']}, status=400)
                if subject not in subjects:
                    return JsonResponse({'success': False, 'errors': ['Not allowed to create exam for this subject']}, status=403)
                try:
                    total_marks_int = int(total_marks) if total_marks else 0
                except (TypeError, ValueError):
                    total_marks_int = 0
                exam = Exam.objects.create(subject=subject, exam_type=exam_type or 'quiz', total_marks=total_marks_int)

            # Parse CSV
            wrapper = TextIOWrapper(csv_file.file, encoding='utf-8')
            reader = csv.DictReader(wrapper)
            successes = 0
            errors = []
            for i, row in enumerate(reader, start=1):
                username = row.get('username')
                marks_val = row.get('marks')
                if not username or not marks_val:
                    errors.append(f"Row {i}: missing columns")
                    continue
                try:
                    student_user = StudentProfile.objects.get(user__username=username)
                except StudentProfile.DoesNotExist:
                    errors.append(f"Row {i}: unknown student {username}")
                    continue
                # ensure enrolled
                if student_user.course != exam.subject.course:
                    errors.append(f"Row {i}: student {username} not enrolled in course")
                    continue
                try:
                    obtained_int = int(marks_val)
                except (TypeError, ValueError):
                    errors.append(f"Row {i}: invalid marks {marks_val}")
                    continue
                StudentMark.objects.update_or_create(student=student_user, exam=exam, defaults={'obtained_marks': obtained_int})
                successes += 1

            return JsonResponse({'success': True, 'imported': successes, 'errors': errors})

        # Allow selecting an existing exam or creating a new one
        exam_id = request.POST.get("exam")
        subject_id = request.POST.get("subject")
        exam_type = request.POST.get("exam_type")
        total_marks = request.POST.get("total_marks")
        student_id = request.POST.get("student")
        marks = request.POST.get("marks")

        # Resolve student
        try:
            student = StudentProfile.objects.get(id=student_id)
        except (StudentProfile.DoesNotExist, TypeError, ValueError):
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': ['Invalid student']}, status=400)
            return HttpResponseForbidden("Invalid student")

        # Get or create exam
        exam = None
        if exam_id:
            try:
                exam = Exam.objects.get(id=exam_id)
                # Ensure teacher is allowed for this exam
                if exam.subject not in subjects:
                    if _is_ajax(request):
                        return JsonResponse({'success': False, 'errors': ['Not allowed to enter marks for this exam']}, status=403)
                    return HttpResponseForbidden("Not allowed to enter marks for this exam")
            except (Exam.DoesNotExist, ValueError):
                exam = None

        if not exam:
            # Create new exam if subject and exam_type provided
            try:
                subject = Subject.objects.get(id=subject_id)
            except (Subject.DoesNotExist, TypeError, ValueError):
                if _is_ajax(request):
                    return JsonResponse({'success': False, 'errors': ['Invalid subject']}, status=400)
                return HttpResponseForbidden("Invalid subject")

            if subject not in subjects:
                if _is_ajax(request):
                    return JsonResponse({'success': False, 'errors': ['Not allowed to create exam for this subject']}, status=403)
                return HttpResponseForbidden("Not allowed to create exam for this subject")

            try:
                total_marks_int = int(total_marks) if total_marks else 0
            except (TypeError, ValueError):
                total_marks_int = 0

            exam = Exam.objects.create(subject=subject, exam_type=exam_type or "quiz", total_marks=total_marks_int)

        # Validate marks
        try:
            obtained_int = int(marks)
        except (TypeError, ValueError):
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': ['Invalid marks value']}, status=400)
            return HttpResponseForbidden("Invalid marks value")

        # Ensure student is in the course for this subject
        if student.course != exam.subject.course:
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': ['Student not enrolled in this course']}, status=403)
            return HttpResponseForbidden("Student not enrolled in this course")

        sm, created = StudentMark.objects.update_or_create(
            student=student,
            exam=exam,
            defaults={"obtained_marks": obtained_int},
        )

        if _is_ajax(request):
            return JsonResponse({'success': True, 'message': 'Marks saved', 'student_id': student.id, 'exam_id': exam.id, 'obtained_marks': sm.obtained_marks, 'created': created})

        return redirect("enter_marks")

    exams = Exam.objects.filter(subject__in=subjects).distinct()
    if assigned_course:
        students = StudentProfile.objects.filter(course=assigned_course)
    else:
        students = StudentProfile.objects.none()

    return render(
        request,
        "marks/enter_marks.html",
        {
            "assigned_course": assigned_course,
            "subjects": subjects,
            "exams": exams,
            "students": students,
        },
    )
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

@login_required
def student_marks(request):
    # 🔒 Student-only protection
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile

    marks = StudentMark.objects.filter(student=student).select_related("exam", "exam__subject")

    # Compute percentage for each mark for easier templating
    for m in marks:
        try:
            if m.exam.total_marks:
                m.percentage = int((m.obtained_marks or 0) * 100 / m.exam.total_marks)
            else:
                m.percentage = None
        except Exception:
            m.percentage = None

    return render(
        request,
        "marks/student_marks.html",
        {
            "marks": marks,
        },
    )


@login_required
def mark_detail_json(request, pk):
    # Student can request details for their own mark
    try:
        sm = StudentMark.objects.select_related('exam', 'exam__subject').get(id=pk)
    except StudentMark.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Not found'}, status=404)

    if not hasattr(request.user, 'student_profile') or sm.student != request.user.student_profile:
        return JsonResponse({'success': False, 'error': 'Forbidden'}, status=403)

    try:
        percentage = int((sm.obtained_marks or 0) * 100 / sm.exam.total_marks) if sm.exam.total_marks else None
    except Exception:
        percentage = None

    payload = {
        'id': sm.id,
        'exam': {
            'id': sm.exam.id,
            'subject': sm.exam.subject.name,
            'exam_type': sm.exam.get_exam_type_display(),
            'total_marks': sm.exam.total_marks,
        },
        'obtained_marks': sm.obtained_marks,
        'percentage': percentage,
    }

    return JsonResponse({'success': True, 'mark': payload})
