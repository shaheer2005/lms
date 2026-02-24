from django.test import Client
from django.contrib.auth import get_user_model
from apps.courses.models import Course
from apps.accounts.models import TeacherProfile, StudentProfile
User = get_user_model()

# teacher
u, _ = User.objects.get_or_create(username='ajax_teacher', defaults={'role':'TEACHER'})
if not u.has_usable_password():
    u.set_password('pass')
    u.save()
TeacherProfile.objects.get_or_create(user=u)
# course
c, _ = Course.objects.get_or_create(name='AJAX101', defaults={'shift':'MORNING','max_students':10,'instructor':u})
# student
s, _ = User.objects.get_or_create(username='ajax_stu')
StudentProfile.objects.get_or_create(user=s, defaults={'course':c})

client = Client()
client.login(username='ajax_teacher', password='pass')
# initial GET
r = client.get('/attendance/mark/')
print('GET', r.status_code)
# send AJAX POST marking student present
payload = {str(s.studentprofile.id): 'on'}
resp = client.post('/attendance/mark/', payload, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
print('AJAX POST status:', resp.status_code)
print('AJAX POST content:', resp.content.decode('utf-8'))
