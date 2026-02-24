from django.urls import path
from . import views

urlpatterns = [
    path("create/", views.create_quiz, name="create_quiz"),
    path("<int:quiz_id>/add-question/", views.add_question, name="add_question"),

    # legacy and student-facing URLs
    path("", views.quiz_list, name="quiz_list"),
    path("<int:quiz_id>/", views.quiz_detail, name="quiz_detail"),

    # student (newer)
    path("student/", views.student_quizzes, name="student_quizzes"),
    path("student/results/", views.student_results, name="student_results"),
    path("<int:quiz_id>/attempt/", views.attempt_quiz, name="attempt_quiz"),
    path("admin/results/", views.admin_results, name="admin_results"),
]
