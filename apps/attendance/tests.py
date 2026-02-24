from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import TeacherProfile
from datetime import date
from .models import TeacherAttendance

User = get_user_model()

class TeacherAttendanceTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username='admin', password='pass', is_staff=True, is_superuser=True)
        self.teacher_user = User.objects.create_user(username='t1', password='pass', role='TEACHER')
        self.teacher = TeacherProfile.objects.create(user=self.teacher_user)

    def test_admin_can_mark_teacher_attendance(self):
        self.client.login(username='admin', password='pass')
        resp = self.client.get(reverse('mark_teacher_attendance'))
        self.assertEqual(resp.status_code, 200)
        # Post present
        resp = self.client.post(reverse('mark_teacher_attendance'), {str(self.teacher.id): 'on'}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(TeacherAttendance.objects.filter(teacher=self.teacher, date=date.today(), status=True).exists())

    def test_non_admin_cannot_access(self):
        self.client.login(username='t1', password='pass')
        resp = self.client.get(reverse('mark_teacher_attendance'))
        self.assertEqual(resp.status_code, 403)


class AssignmentRequestTests(TestCase):
    def setUp(self):
        from django.core import mail
        self.admin = User.objects.create_user(username='admin', password='pass', is_staff=True, is_superuser=True, email='admin@example.com')
        self.teacher_user = User.objects.create_user(username='teach_req', password='pass', role='TEACHER', email='teach_req@example.com')
        self.teacher = TeacherProfile.objects.create(user=self.teacher_user)

    def test_request_creates_records_and_sends_email(self):
        self.client.login(username='teach_req', password='pass')
        resp = self.client.post(reverse('request_course_assignment'), {'note': 'Please assign me'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        self.assertJSONEqual(resp.content, {'success': True, 'message': 'Assignment request submitted'})
        from apps.attendance.models import CourseAssignmentRequest, AdminNotification
        self.assertTrue(CourseAssignmentRequest.objects.filter(teacher=self.teacher).exists())
        self.assertTrue(AdminNotification.objects.filter(message__icontains='teach_req').exists())
        # email sent to admin
        from django.core import mail
        self.assertGreaterEqual(len(mail.outbox), 1)
        # message content and HTML alternative
        # There may be multiple messages (the AdminNotification also sends). Ensure at least one matches the Course assignment subject
        from django.core import mail as _mail
        subjects = [m.subject for m in _mail.outbox]
        self.assertTrue(any('Course assignment request: teach_req' in s for s in subjects))
        # Also ensure at least one message contains an HTML alternative
        self.assertTrue(any(hasattr(m, 'alternatives') and len(getattr(m, 'alternatives', [])) >= 1 for m in _mail.outbox))


class StudentAttendanceTemplateTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='s1', password='pw', role='STUDENT')
        from apps.accounts.models import StudentProfile
        self.student = StudentProfile.objects.create(user=self.user, student_id='S1')
        self.client.login(username='s1', password='pw')

    def test_student_attendance_page_shows_course_heading(self):
        resp = self.client.get(reverse('student_attendance'))
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        # Check that the Course header exists and there is no stray '<'
        self.assertIn('<th>Course</th>', content)
        self.assertNotIn('<<h3>', content)

class AttendanceTemplateTests(TestCase):
    def setUp(self):
        User = get_user_model()
        # Teacher
        self.teacher_user = User.objects.create_user(username='t1', password='pass', role='TEACHER')
        from apps.accounts.models import TeacherProfile
        TeacherProfile.objects.create(user=self.teacher_user)

        # Course and subject
        from apps.courses.models import Course, Subject
        self.course = Course.objects.create(name='Test Course', shift='MORNING', max_students=20, instructor=self.teacher_user)
        self.subject = Subject.objects.create(name='Test Subject', course=self.course)

        # Student
        self.student_user = User.objects.create_user(username='s1', password='pass', role='STUDENT')
        from apps.accounts.models import StudentProfile
        StudentProfile.objects.create(user=self.student_user, student_id='S1', course=self.course)

    def test_mark_attendance_shows_students(self):
        # Login as teacher and access mark attendance page
        logged = self.client.login(username='t1', password='pass')
        self.assertTrue(logged)

        url = reverse('attendance:mark_attendance')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        # Student username should appear in the rendered page
        self.assertIn('s1', content)
    def test_attendance_page_includes_css_and_progress(self):
        # Create a course and an attendance record so the summary renders
        from apps.courses.models import Course
        from apps.attendance.models import Attendance
        course = Course.objects.create(name='TCSS', shift='MORNING', max_students=10)
        # assign student to course and create attendance
        self.student.course = course
        self.student.save()
        Attendance.objects.create(student=self.student, course=course, date=date.today(), status=True)

        resp = self.client.get(reverse('student_attendance'))
        self.assertEqual(resp.status_code, 200)
        # verify CSS link and visual elements exist in rendered HTML
        self.assertContains(resp, 'attendance_student.css')
        self.assertContains(resp, 'progress-bar')
        self.assertContains(resp, 'badge')
        self.assertContains(resp, '<table')

    def test_attendance_page_includes_chart_canvas_and_js(self):
        resp = self.client.get(reverse('student_attendance'))
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        self.assertIn('attendanceChart', content)
        self.assertIn('attendance_charts.js', content)
        self.assertIn('cdn.jsdelivr.net/npm/chart.js', content)

    def test_attendance_history_styled_with_badges(self):
        # ensure there are both present and absent records
        from apps.courses.models import Course
        from apps.attendance.models import Attendance
        course = Course.objects.create(name='HistCourse', shift='MORNING', max_students=10)
        # add two records
        from datetime import timedelta
        a1 = Attendance.objects.create(student=self.student, course=course, date=date.today(), status=True)
        a2 = Attendance.objects.create(student=self.student, course=course, date=(date.today() - timedelta(days=1)), status=False)

        resp = self.client.get(reverse('student_attendance'))
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        # check history table class and badges
        self.assertIn('attendance-history', content)
        self.assertIn('badge-present', content)
        self.assertIn('badge-absent', content)
        # formatted date should appear (e.g., 'Dec')
        self.assertRegex(content, r"[A-Za-z]{3}\s\d{1,2},\s\d{4}")


class StudentAttendanceDataTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='sdata', password='pw', role='STUDENT')
        from apps.accounts.models import StudentProfile
        self.student = StudentProfile.objects.create(user=self.user, student_id='SD1')
        self.client.login(username='sdata', password='pw')

    def test_attendance_data_endpoint_returns_expected_shape(self):
        from apps.courses.models import Course
        from apps.attendance.models import Attendance
        from datetime import timedelta
        c1 = Course.objects.create(name='C1', shift='MORNING', max_students=10)
        c2 = Course.objects.create(name='C2', shift='MORNING', max_students=10)
        # attach student
        self.student.course = c1
        self.student.save()
        # create attendance for 3 dates
        dates = [date.today() - timedelta(days=i) for i in range(3)]
        Attendance.objects.create(student=self.student, course=c1, date=dates[2], status=True)
        Attendance.objects.create(student=self.student, course=c1, date=dates[1], status=False)
        Attendance.objects.create(student=self.student, course=c2, date=dates[0], status=True)

        resp = self.client.get(reverse('attendance:student_attendance_data'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('labels', data)
        self.assertIn('courses', data)
        self.assertTrue(len(data['labels']) >= 1)
        # courses should be a list of objects with name and data array
        self.assertTrue(isinstance(data['courses'], list))
        for c in data['courses']:
            self.assertIn('course', c)
            self.assertIn('data', c)
            self.assertEqual(len(c['data']), len(data['labels']))


class AdminActionsTests(TestCase):
    def setUp(self):
        from django.core import mail
        self.admin = User.objects.create_user(username='admin2', password='pass', is_staff=True, is_superuser=True, email='admin2@example.com')
        self.client.login(username='admin2', password='pass')
        self.teacher_user = User.objects.create_user(username='ta_admin', password='pass', role='TEACHER', email='ta_admin@example.com')
        from apps.accounts.models import TeacherProfile
        self.teacher = TeacherProfile.objects.create(user=self.teacher_user)
        from apps.attendance.models import CourseAssignmentRequest
        self.req = CourseAssignmentRequest.objects.create(teacher=self.teacher, note='please')
        from apps.courses.models import Course
        self.course1 = Course.objects.create(name='Avail1', shift='MORNING', max_students=10)
        self.course2 = Course.objects.create(name='Avail2', shift='EVENING', max_students=10)

    def test_assign_first_available_course_action(self):
        from django.urls import reverse
        changelist = reverse('admin:attendance_courseassignmentrequest_changelist')
        resp = self.client.post(changelist, {'action': 'assign_first_available_course', '_selected_action': [str(self.req.id)]}, follow=True)
        self.assertEqual(resp.status_code, 200)
        # course should be assigned to teacher
        from apps.courses.models import Course
        self.course1.refresh_from_db()
        assigned = Course.objects.filter(instructor=self.teacher_user).exists()
        self.assertTrue(assigned)
        # request should be marked processed and admin notification created
        from apps.attendance.models import CourseAssignmentRequest, AdminNotification
        self.req.refresh_from_db()
        self.assertTrue(self.req.processed)
        self.assertTrue(AdminNotification.objects.filter(subject__icontains='Assignment processed').exists())
        # email should have been sent for the admin notification
        from django.core import mail
        self.assertGreaterEqual(len(mail.outbox), 1)
        # last message should be a Notification email and have HTML alt
        msg = mail.outbox[-1]
        self.assertIn('Notification:', msg.subject)
        self.assertTrue(hasattr(msg, 'alternatives') and len(msg.alternatives) >= 1)

    def test_assign_course_view_post(self):
        from django.urls import reverse
        url = reverse('admin:attendance_assign_course', args=[self.req.id])
        resp = self.client.post(url, {'course': str(self.course2.id)}, follow=True)
        self.assertEqual(resp.status_code, 200)
        from apps.courses.models import Course
        self.course2.refresh_from_db()
        self.assertEqual(self.course2.instructor, self.teacher_user)
        self.req.refresh_from_db()
        self.assertTrue(self.req.processed)
        from django.core import mail
        self.assertGreaterEqual(len(mail.outbox), 1)
        msg = mail.outbox[-1]
        self.assertIn('Notification:', msg.subject)
        self.assertTrue(hasattr(msg, 'alternatives') and len(msg.alternatives) >= 1)


class AssignCommandTests(TestCase):
    def setUp(self):
        from django.core.management import call_command
        self.teacher1 = User.objects.create_user(username='ta1', password='p', role='TEACHER')
        self.teacher2 = User.objects.create_user(username='ta2', password='p', role='TEACHER')
        from apps.courses.models import Course
        Course.objects.create(name='C1', shift='MORNING', max_students=10)
        Course.objects.create(name='C2', shift='EVENING', max_students=10)

    def test_assign_all_command(self):
        from django.core.management import call_command
        call_command('assign_teacher_course', '--all')
        from apps.courses.models import Course
        self.assertTrue(Course.objects.filter(instructor__isnull=False).count() >= 1)

