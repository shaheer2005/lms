from django.test import Client
from django.contrib.auth import get_user_model
User = get_user_model()
# create teacher user if not exists
u, created = User.objects.get_or_create(username='testteach_css', defaults={'role':'TEACHER'})
if created:
    u.set_password('pass')
    u.save()
from apps.accounts.models import TeacherProfile, StudentProfile
TeacherProfile.objects.get_or_create(user=u)
from apps.courses.models import Course
c, _ = Course.objects.get_or_create(name='CSS101', defaults={'shift':'MORNING','max_students':10,'instructor':u})
# create student
from django.contrib.auth import get_user_model
User = get_user_model()
s, _ = User.objects.get_or_create(username='stu1')
StudentProfile.objects.get_or_create(user=s, defaults={'course':c})

client = Client()
client.login(username='testteach_css', password='pass')
resp = client.get('/attendance/mark/')
content = resp.content.decode('utf-8')
print('STATUS', resp.status_code)
print('HAS_CSS_LINK', 'attendance_mark.css' in content)
print(content[:800])
