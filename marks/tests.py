from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import TeacherProfile, StudentProfile
from apps.courses.models import Course, Subject
from .models import Exam, StudentMark

User = get_user_model()

class MarksAjaxTests(TestCase):
    def setUp(self):
        # teacher & student
        self.teacher_user = User.objects.create_user(username='t1', password='p', role='TEACHER')
        TeacherProfile.objects.create(user=self.teacher_user)
        self.student_user = User.objects.create_user(username='s1', password='p', role='STUDENT')
        self.student_profile = StudentProfile.objects.create(user=self.student_user, student_id='S1')

        # course/subject assign teacher as instructor
        self.course = Course.objects.create(name='C1', shift='MORNING', max_students=10, instructor=self.teacher_user)
        self.subject = Subject.objects.create(name='Sub1', course=self.course)
        # Enroll student
        self.student_profile.course = self.course
        self.student_profile.save()

    def test_teacher_can_submit_marks_via_ajax(self):
        self.client.login(username='t1', password='p')
        url = reverse('enter_marks')
        data = {'subject': self.subject.id, 'exam_type': 'mid', 'total_marks': '100', 'student': self.student_profile.id, 'marks': '78'}
        resp = self.client.post(url, data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertTrue(payload.get('success'))
        self.assertEqual(int(payload.get('obtained_marks')), 78)
        # verify DB
        sm = StudentMark.objects.get(student=self.student_profile)
        self.assertEqual(sm.obtained_marks, 78)

    def test_invalid_student_ajax(self):
        self.client.login(username='t1', password='p')
        url = reverse('enter_marks')
        data = {'subject': self.subject.id, 'exam_type': 'mid', 'total_marks': '100', 'student': 99999, 'marks': '78'}
        resp = self.client.post(url, data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        payload = resp.json()
        self.assertFalse(payload.get('success'))
        self.assertIn('Invalid student', ' '.join(payload.get('errors', [])))

    def test_csv_upload_imports_marks(self):
        # teacher uploads a CSV with username,marks
        self.client.login(username='t1', password='p')
        url = reverse('enter_marks')
        # create exam via subject info
        with open('test_marks.csv', 'w', encoding='utf-8') as f:
            f.write('username,marks\n')
            f.write(f'{self.student_user.username},85\n')
        with open('test_marks.csv', 'rb') as f:
            data = {'subject': self.subject.id, 'exam_type': 'quiz', 'total_marks': '50', 'csv_file': f}
            resp = self.client.post(url, data)
        # expect JSON response when file uploaded (non-ajax returns JSON for CSV in our view)
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertTrue(payload.get('success'))
        self.assertEqual(payload.get('imported'), 1)
        sm = StudentMark.objects.get(student=self.student_profile)
        self.assertEqual(sm.obtained_marks, 85)

    def test_student_marks_page_includes_css_and_table(self):
        # Create an exam and mark for a student and verify the student page
        exam = Exam.objects.create(subject=self.subject, exam_type='quiz', total_marks=50)
        StudentMark.objects.create(student=self.student_profile, exam=exam, obtained_marks=42)

        # login as student
        self.client.login(username='s1', password='p')
        resp = self.client.get(reverse('student_marks'))
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        self.assertIn('marks_student.css', content)
        self.assertIn('table table-bordered', content)

    def test_mark_detail_endpoint_for_student(self):
        exam = Exam.objects.create(subject=self.subject, exam_type='quiz', total_marks=50)
        sm = StudentMark.objects.create(student=self.student_profile, exam=exam, obtained_marks=42)
        self.client.login(username='s1', password='p')
        url = reverse('mark_detail', args=[sm.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        payload = resp.json()
        self.assertTrue(payload.get('success'))
        self.assertEqual(payload['mark']['id'], sm.id)
        self.assertEqual(payload['mark']['obtained_marks'], 42)

    def test_other_student_cannot_fetch_details(self):
        exam = Exam.objects.create(subject=self.subject, exam_type='quiz', total_marks=50)
        sm = StudentMark.objects.create(student=self.student_profile, exam=exam, obtained_marks=42)
        other = User.objects.create_user(username='s2', password='p', role='STUDENT')
        StudentProfile.objects.create(user=other, student_id='S2')
        self.client.login(username='s2', password='p')
        url = reverse('mark_detail', args=[sm.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 403)
