#!/usr/bin/env python
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
import django
django.setup()
from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()

client = Client()
if not User.objects.filter(username='demo_student').exists():
    print('demo_student missing; run manage.py seed_demo')
    raise SystemExit(1)

# ensure there is at least one attendance record so the summary renders
from apps.accounts.models import StudentProfile
from apps.courses.models import Course
from apps.attendance.models import Attendance
stu = User.objects.get(username='demo_student')
student_profile = StudentProfile.objects.get(user=stu)
course = Course.objects.filter(name='DemoCourse').first()
from django.utils import timezone
if course and not Attendance.objects.filter(student=student_profile, course=course).exists():
    Attendance.objects.create(student=student_profile, course=course, date=timezone.now().date(), status=True)

logged_in = client.login(username='demo_student', password='pass123')
print('LOGIN', logged_in)
resp = client.get('/attendance/student/')
print('STATUS', resp.status_code)
content = resp.content.decode('utf-8')
print('attendance_student.css in page?', 'attendance_student.css' in content)
print('table table-bordered in page?', 'table table-bordered' in content)
print('progress-bar present?', 'progress-bar' in content)
print('badge present?', 'badge bg-warning' in content or 'badge bg-success' in content)
# print a short body snippet
start = content.find('<div class="card">')
end = start + 800 if start != -1 else 400
print(content[start:end])
