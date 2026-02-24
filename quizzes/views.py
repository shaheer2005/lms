from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Quiz, Question
from apps.courses.models import Subject, Course
from .forms import CreateQuizForm
from django.contrib import messages


@login_required
def create_quiz(request):
    if not hasattr(request.user, "teacherprofile"):
        return HttpResponseForbidden("Teachers only")

    teacher = request.user.teacherprofile
    form = CreateQuizForm(teacher=teacher)

    if request.method == "POST":
        form = CreateQuizForm(request.POST, teacher=teacher)
        if form.is_valid():
            title = form.cleaned_data['title']
            course = form.cleaned_data['course']  # Now this is a Course instance
            subject = form.cleaned_data['subject']  # Now this is a Subject instance
            total_marks = form.cleaned_data['total_marks']
            time_limit = form.cleaned_data['time_limit']

            # Verify that the subject belongs to the selected course
            if subject.course_id != course.id:
                messages.error(request, 'Selected subject does not belong to the selected course')
                return redirect('create_quiz')

            # Verify teacher has access to this course
            if not (course.instructor == teacher.user or course.ta == teacher.user):
                messages.error(request, 'You do not have permission to create quiz for this course')
                return redirect('create_quiz')

            Quiz.objects.create(
                title=title,
                subject=subject,
                course=course,
                teacher=teacher,
                total_marks=total_marks,
                time_limit=time_limit,
            )
            messages.success(request, 'Quiz created successfully')
            return redirect('create_quiz')
        # else fall through to render with errors

    quizzes = Quiz.objects.filter(teacher=teacher)

    # Courses and subjects available to this teacher
    courses = Course.objects.filter(Q(instructor=teacher.user) | Q(ta=teacher.user)).distinct()
    subjects = Subject.objects.filter(course__in=courses).distinct()

    return render(
        request,
        "quizzes/create_quiz.html",
        {
            "quizzes": quizzes,
            "form": form,
            "courses": courses,
            "subjects": subjects,
        },
    )


@login_required
def add_question(request, quiz_id):
    if not hasattr(request.user, "teacherprofile"):
        return HttpResponseForbidden("Teachers only")

    quiz = get_object_or_404(Quiz, id=quiz_id, teacher=request.user.teacherprofile)

    if request.method == "POST":
        Question.objects.create(
            quiz=quiz,
            text=request.POST["text"],
            option_a=request.POST["option_a"],
            option_b=request.POST["option_b"],
            option_c=request.POST["option_c"],
            option_d=request.POST["option_d"],
            correct_option=request.POST["correct_option"],
        )
        return redirect("add_question", quiz_id=quiz.id)

    questions = Question.objects.filter(quiz=quiz)

    return render(
        request,
        "quizzes/add_question.html",
        {
            "quiz": quiz,
            "questions": questions,
        },
    )
from django.utils import timezone
from .models import QuizAttempt


@login_required
def student_quizzes(request):
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile

    # Only show quizzes for the student's course that are active
    quizzes = Quiz.objects.filter(is_active=True, course=student.course)

    attempted = QuizAttempt.objects.filter(student=student).values_list("quiz_id", flat=True)

    return render(
        request,
        "quizzes/student_quizzes.html",
        {
            "quizzes": quizzes,
            "attempted": attempted,
        },
    )


@login_required
def attempt_quiz(request, quiz_id):
    if not hasattr(request.user, "student_profile"):
        raise Exception(f"Forbidden(Students only): user={request.user}, is_authenticated={getattr(request.user,'is_authenticated',None)}, has_student_profile={hasattr(request.user,'student_profile')})")

    student = request.user.student_profile
    quiz = get_object_or_404(Quiz, id=quiz_id, is_active=True)

    questions = Question.objects.filter(quiz=quiz)

    if request.method == "POST":
        # ❌ Prevent multiple attempts on POST
        if QuizAttempt.objects.filter(student=student, quiz=quiz).exists():
            return HttpResponseForbidden("Quiz already attempted")

        score = 0

        for q in questions:
            # Accept both 'question_{id}' and legacy numeric keys
            selected = request.POST.get(f"question_{q.id}") or request.POST.get(str(q.id))
            if selected == q.correct_option:
                score += 1

        QuizAttempt.objects.create(
            quiz=quiz,
            student=student,
            score=score,
            total=questions.count(),
        )

        return redirect('/dashboard/student/')

    return render(
        request,
        "quizzes/attempt_quiz.html",
        {
            "quiz": quiz,
            "questions": questions,
        },
    )


@login_required
def quiz_list(request):
    # Legacy endpoint expected at '/quizzes/'
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile
    quizzes = Quiz.objects.filter(is_active=True, course=student.course)
    attempted = QuizAttempt.objects.filter(student=student).values_list("quiz_id", flat=True)

    return render(
        request,
        "quizzes/student_quizzes.html",
        {
            "quizzes": quizzes,
            "attempted": attempted,
        },
    )


@login_required
def quiz_detail(request, quiz_id):
    # Legacy detail URL that used numeric POST keys and expected '/quizzes/<id>/'
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    # Reuse attempt_quiz logic but accept legacy POST shapes
    return attempt_quiz(request, quiz_id)
@login_required
def student_results(request):
    if not hasattr(request.user, "student_profile"):
        return HttpResponseForbidden("Students only")

    student = request.user.student_profile

    attempts = QuizAttempt.objects.filter(student=student).select_related("quiz", "quiz__subject")

    return render(
        request,
        "quizzes/student_results.html",
        {
            "attempts": attempts,
        },
    )


@login_required
def admin_results(request):
    # Admin or Teacher can view
    if not (request.user.is_staff or hasattr(request.user, "teacherprofile")):
        return HttpResponseForbidden("Admins/Teachers only")

    if hasattr(request.user, "teacherprofile"):
        # Teacher: Only show quiz attempts from their course
        teacher = request.user.teacherprofile
        from apps.courses.models import Course
        assigned_course = Course.objects.filter(instructor=request.user).first()
        
        if assigned_course:
            attempts = QuizAttempt.objects.filter(
                quiz__course=assigned_course
            ).select_related("quiz", "quiz__subject", "student", "student__user").order_by("-submitted_at")
        else:
            attempts = QuizAttempt.objects.none()
    else:
        # Admin: Show all attempts
        attempts = QuizAttempt.objects.select_related(
            "quiz", "quiz__subject", "student", "student__user"
        ).order_by("-submitted_at")

    return render(
        request,
        "quizzes/admin_results.html",
        {
            "attempts": attempts,
        },
    )
