import os
import sys
# Ensure project root is on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from apps.courses.models import Course, Subject
from apps.accounts.models import TeacherProfile

User = get_user_model()

# create user and teacher profile
u, created = User.objects.get_or_create(username='quiz_teacher', defaults={'role':'TEACHER'})
if created:
    u.set_password('pass')
    u.save()
TeacherProfile.objects.get_or_create(user=u)

# create course and subject
c, _ = Course.objects.get_or_create(name='QuizCourse', defaults={'shift':'MORNING','max_students':10, 'instructor':u})
# Ensure instructor is set in case Course existed without instructor
if c.instructor_id != u.id:
    c.instructor = u
    c.save()
subj, _ = Subject.objects.get_or_create(name='Basics', course=c)

client = Client()
client.login(username='quiz_teacher', password='pass')
r = client.get('/quizzes/create/')
print('STATUS', r.status_code)
print(r.content.decode('utf-8')[:400])
