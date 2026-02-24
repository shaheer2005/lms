from django.urls import path
from .views import mark_attendance, student_attendance, mark_teacher_attendance, request_course_assignment, student_attendance_data

app_name = 'attendance'

urlpatterns = [
    path('mark/', mark_attendance, name='mark_attendance'),
    path('teacher/', mark_teacher_attendance, name='mark_teacher_attendance'),
    path('student/', student_attendance, name='student_attendance'),
    path('student/data/', student_attendance_data, name='student_attendance_data'),
    path('request-assignment/', request_course_assignment, name='request_course_assignment'),
]
