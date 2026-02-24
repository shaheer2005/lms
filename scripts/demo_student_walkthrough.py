#!/usr/bin/env python
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_core.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from apps.accounts.models import StudentProfile, TeacherProfile
from apps.courses.models import Course, Subject
from apps.enrollment.models import Enrollment
from marks.models import Exam, StudentMark
from quizzes.models import Quiz

User = get_user_model()

# Create demo teacher
teacher_user, created = User.objects.get_or_create(username='demo_teacher', defaults={'role': 'TEACHER'})
if created:
    teacher_user.set_password('pass123')
    teacher_user.save()
    TeacherProfile.objects.create(user=teacher_user)
else:
    teacher_user.role = 'TEACHER'
    teacher_user.set_password('pass123')
    teacher_user.save()
    TeacherProfile.objects.get_or_create(user=teacher_user)

# Create course & subject
course, _ = Course.objects.get_or_create(name='DemoCourse', defaults={'shift': 'MORNING', 'max_students': 20, 'instructor': teacher_user})
if course.instructor_id != teacher_user.id:
    course.instructor = teacher_user
    course.save()

subject, _ = Subject.objects.get_or_create(name='DemoSubject', course=course)

# Create demo student
student_user, created = User.objects.get_or_create(username='demo_student', defaults={'role': 'STUDENT'})
if created:
    student_user.set_password('pass123')
    student_user.save()
    StudentProfile.objects.create(user=student_user, student_id='DEMO1')
else:
    student_user.role = 'STUDENT'
    student_user.set_password('pass123')
    student_user.save()
    StudentProfile.objects.get_or_create(user=student_user, defaults={'student_id': 'DEMO1'})

student_profile = student_user.student_profile

# Ensure there's an exam & mark for the student
exam, _ = Exam.objects.get_or_create(subject=subject, exam_type='quiz', defaults={'total_marks': 50})
StudentMark.objects.update_or_create(student=student_profile, exam=exam, defaults={'obtained_marks': 42})

# Create an active quiz for the student to see
quiz, _ = Quiz.objects.get_or_create(title='Demo Quiz', subject=subject, defaults={'is_active': True, 'total_marks': 10, 'teacher': teacher_user.teacherprofile if hasattr(teacher_user, 'teacherprofile') else None})
if not quiz.is_active:
    quiz.is_active = True
    quiz.save()

# Client walkthrough
c = Client()
print('Logging in as demo_student...')
resp = c.post('/login/student/', {'username': 'demo_student', 'password': 'pass123'}, follow=True)
print('Login response status:', resp.status_code)
print('Redirect chain:', [r.status_code for r in resp.redirect_chain])

# Visit courses and enroll
print('\nVisiting course list...')
resp = c.get('/enrollment/')
print('Course list status:', resp.status_code)
if 'DemoCourse' in resp.content.decode('utf-8'):
    print('Found DemoCourse on course list page')

print('\nEnrolling into course...')
resp = c.post(f'/enrollment/enroll/{course.id}/', follow=True)
print('Enroll response status:', resp.status_code)
print('Enrolled? ', Enrollment.objects.filter(course=course, student=student_profile).exists())

# View attendance
print('\nViewing attendance page...')
resp = c.get('/attendance/student/')
print('Attendance status:', resp.status_code)
print('Attendance page snippet:')
print('\n'.join(resp.content.decode('utf-8').splitlines()[:15]))

# View marks
print('\nViewing marks page...')
resp = c.get('/marks/student/')
print('Marks status:', resp.status_code)
print('Marks page snippet:')
print('\n'.join(resp.content.decode('utf-8').splitlines()[:15]))

# View quizzes
print('\nViewing quizzes page...')
resp = c.get('/quizzes/student/')
print('Quizzes status:', resp.status_code)
print('Quizzes page snippet:')
print('\n'.join(resp.content.decode('utf-8').splitlines()[:15]))

# Apply scholarship
print('\nApplying for scholarship...')
resp = c.post('/student/finance/apply-scholarship/', {'reason': 'Need support', 'discount_percentage': '50'}, follow=True)
print('Apply scholarship status:', resp.status_code)
if 'Your scholarship application has been submitted successfully' in resp.content.decode('utf-8'):
    print('Scholarship application submitted successfully')
else:
    print('Scholarship application response snippet:')
    print('\n'.join(resp.content.decode('utf-8').splitlines()[:15]))

print('\nWalkthrough complete.')
