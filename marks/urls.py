from django.urls import path
from . import views

urlpatterns = [
    path("enter/", views.enter_marks, name="enter_marks"),
    path("student/", views.student_marks, name="student_marks"),  # 👈 NEW
    path("api/mark/<int:pk>/", views.mark_detail_json, name="mark_detail"),
]
