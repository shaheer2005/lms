from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import TeacherProfile, StudentProfile

User = get_user_model()

class ReportsAccessTests(TestCase):
    def setUp(self):
        # admin
        self.admin = User.objects.create_user('admintest', password='pass')
        self.admin.is_superuser = True
        self.admin.is_staff = True
        self.admin.save()

        # teacher
        self.teacher = User.objects.create_user('teachtest', password='pass')
        self.teacher.role = 'TEACHER'
        self.teacher.save()
        TeacherProfile.objects.create(user=self.teacher)

        # student
        self.student = User.objects.create_user('studtest', password='pass')
        self.student.role = 'STUDENT'
        self.student.save()
        StudentProfile.objects.create(user=self.student, student_id='S999')

        self.client = Client()

    def test_anonymous_redirects_to_login(self):
        resp = self.client.get(reverse('attendance_report'))
        self.assertEqual(resp.status_code, 302)

    def test_admin_can_access_reports(self):
        self.client.login(username='admintest', password='pass')
        resp = self.client.get(reverse('attendance_report'))
        self.assertEqual(resp.status_code, 200)

    def test_teacher_can_access_reports(self):
        self.client.login(username='teachtest', password='pass')
        resp = self.client.get(reverse('attendance_report'))
        self.assertEqual(resp.status_code, 200)

    def test_student_cannot_access_reports(self):
        self.client.login(username='studtest', password='pass')
        resp = self.client.get(reverse('attendance_report'))
        self.assertEqual(resp.status_code, 302)


class ReportsCSVTests(TestCase):
    def setUp(self):
        # admin
        self.admin = User.objects.create_user('csvadmin', password='pass')
        self.admin.is_superuser = True
        self.admin.is_staff = True
        self.admin.save()

        # student user and profile
        self.student_user = User.objects.create_user('csvstudent', password='pass')
        self.student_user.role = 'STUDENT'
        self.student_user.save()
        self.student = StudentProfile.objects.create(user=self.student_user, student_id='CSV1')

        # course and subject and exam
        from apps.courses.models import Course, Subject
        from marks.models import Exam

        self.course = Course.objects.create(name='CSV Course', shift='MORNING')
        self.subject = Subject.objects.create(name='CSV Subject', course=self.course)
        self.exam = Exam.objects.create(subject=self.subject, exam_type='quiz', total_marks=100)

        # sample attendance and mark and scholarship
        from apps.attendance.models import Attendance
        from apps.finance.models import ScholarshipApplication
        from marks.models import StudentMark

        Attendance.objects.create(student=self.student, course=self.course, date='2025-12-01', status=True)
        StudentMark.objects.create(student=self.student, exam=self.exam, obtained_marks=88)
        ScholarshipApplication.objects.create(student=self.student, reason='Need help', discount_percentage=50, status='pending')

        self.client = Client()

    def test_admin_can_export_attendance_csv(self):
        self.client.login(username='csvadmin', password='pass')
        resp = self.client.get(reverse('attendance_export'))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('text/csv', resp['Content-Type'])
        content = resp.content.decode()
        self.assertIn('student_username,course,date,status,is_cancelled', content.splitlines()[0])
        self.assertIn('csvstudent', content)

    def test_non_admin_cannot_export_attendance(self):
        self.client.login(username='csvstudent', password='pass')
        resp = self.client.get(reverse('attendance_export'))
        self.assertEqual(resp.status_code, 403)

    def test_admin_can_export_marks_csv(self):
        self.client.login(username='csvadmin', password='pass')
        resp = self.client.get(reverse('marks_export'))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('text/csv', resp['Content-Type'])
        self.assertIn('csvstudent', resp.content.decode())

    def test_admin_can_export_scholarships_csv(self):
        self.client.login(username='csvadmin', password='pass')
        resp = self.client.get(reverse('scholarships_export'))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('text/csv', resp['Content-Type'])
        self.assertIn('csvstudent', resp.content.decode())

