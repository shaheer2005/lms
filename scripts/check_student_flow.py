import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.courses.models import Course, Subject
from apps.attendance.models import Attendance
from marks.models import Exam, StudentMark
from quizzes.models import Quiz, Question
from apps.accounts.models import StudentProfile, TeacherProfile

User = get_user_model()

# create teacher
teach, _ = User.objects.get_or_create(username='flow_teacher', defaults={'role':'TEACHER'})
if _.__class__ is bool and _:
    teach.set_password('pass')
    teach.save()
TeacherProfile.objects.get_or_create(user=teach)

# create student
stu, created = User.objects.get_or_create(username='flow_student', defaults={'role':'STUDENT'})
if created:
    stu.set_password('pass')
    stu.save()
student_profile, _ = StudentProfile.objects.get_or_create(user=stu, defaults={'student_id':'FLOW001'})

# create course and subject
course, _ = Course.objects.get_or_create(name='Flow Course', defaults={'shift':'MORNING','max_students':10,'instructor':teach})
subject, _ = Subject.objects.get_or_create(name='Flow Subject', course=course)

# create attendance and marks
Attendance.objects.get_or_create(student=student_profile, course=course, date=timezone.now(), defaults={'status':True})
exam, _ = Exam.objects.get_or_create(subject=subject, exam_type='quiz', total_marks=100)
StudentMark.objects.get_or_create(student=student_profile, exam=exam, defaults={'obtained_marks':85})

# create a quiz and question
quiz, _ = Quiz.objects.get_or_create(title='Flow Quiz', course=course, teacher=teach.teacherprofile, defaults={'total_marks':10, 'time_limit':10})
Question.objects.get_or_create(quiz=quiz, text='2+2?', option_a='3', option_b='4', option_c='22', option_d='5', correct_option='B')

client = Client()
logged_in = client.login(username='flow_student', password='pass')
print('LOGIN', logged_in)

r = client.get('/dashboard/student/')
print('DASHBOARD', r.status_code)
print(r.content.decode('utf-8')[:400])

r = client.get('/quizzes/student/')
print('QUIZZES LIST', r.status_code)
print('Has Flow Quiz?', 'Flow Quiz' in r.content.decode('utf-8'))

r = client.get(f'/quizzes/{quiz.id}/')
print('QUIZ DETAIL', r.status_code)

r = client.get('/attendance/student/')
print('ATTENDANCE', r.status_code)
print(r.content.decode('utf-8')[:400])

r = client.get('/enrollment/')
print('COURSE LIST', r.status_code)
print('Has Flow Course?', 'Flow Course' in r.content.decode('utf-8'))

# attempt enrollment
r = client.post(f'/enrollment/enroll/{course.id}/')
print('ENROLL', r.status_code)
print(r.content.decode('utf-8')[:400])

# check marks page
r = client.get('/marks/student/')
print('MARKS PAGE', r.status_code)
print(r.content.decode('utf-8')[:400])

# check quiz results page
r = client.get('/quizzes/student/results/')
print('QUIZ RESULTS', r.status_code)
print(r.content.decode('utf-8')[:400])
