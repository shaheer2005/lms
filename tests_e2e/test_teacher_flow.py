import os
import django
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from apps.accounts.models import TeacherProfile, StudentProfile
from apps.courses.models import Course, Subject
from apps.attendance.models import Attendance
from marks.models import Exam, StudentMark
from quizzes.models import Quiz, Question

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_core.settings')
django.setup()

User = get_user_model()

class TeacherFlowE2ETest(TestCase):
    def setUp(self):
        # Create teacher user and profile
        self.teacher_user = User.objects.create_user(username='teacher_test', password='pass', role='TEACHER')
        self.teacher_profile = TeacherProfile.objects.create(user=self.teacher_user)

        # Create course and subject assigned to teacher
        self.course = Course.objects.create(name='Test Course', shift='MORNING', instructor=self.teacher_user)
        self.subject = Subject.objects.create(name='Test Subject', course=self.course)

        # Create student for testing
        self.student_user = User.objects.create_user(username='student_test', password='pass', role='STUDENT')
        self.student_profile = StudentProfile.objects.create(user=self.student_user, student_id='S001')
        self.student_profile.course = self.course
        self.student_profile.save()

        self.client = Client()

    def test_teacher_login_and_dashboard(self):
        # Login
        resp = self.client.post('/login/', {'username': 'teacher_test', 'password': 'pass'})
        self.assertEqual(resp.status_code, 302)  # Redirect to dashboard

        # Access teacher dashboard
        resp = self.client.get('/dashboard/teacher/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Teacher Dashboard')

    def test_teacher_marks_entry(self):
        self.client.login(username='teacher_test', password='pass')

        # Enter marks via POST (create exam and mark)
        resp = self.client.post('/marks/enter/', {
            'student': str(self.student_profile.id),
            'subject': str(self.subject.id),
            'exam_type': 'quiz',
            'total_marks': '100',
            'marks': '85'
        })
        self.assertEqual(resp.status_code, 302)  # Redirect after success
        self.assertTrue(StudentMark.objects.filter(student=self.student_profile, exam__subject=self.subject, obtained_marks=85).exists())

    def test_teacher_attendance_marking(self):
        self.client.login(username='teacher_test', password='pass')

        # Mark attendance
        resp = self.client.post('/attendance/mark/', {
            str(self.student_profile.id): 'on'  # Checkbox for present
        })
        self.assertEqual(resp.status_code, 302)  # Redirect after success

        # Check attendance recorded
        from datetime import date
        today = date.today()
        attendance = Attendance.objects.filter(course=self.course, student=self.student_profile, date=today).first()
        self.assertIsNotNone(attendance)
        self.assertEqual(attendance.status, True)

    def test_teacher_quiz_creation_and_questions(self):
        self.client.login(username='teacher_test', password='pass')

        # Create quiz
        resp = self.client.post('/quizzes/create/', {
            'course': self.course.name,
            'subject': self.subject.name,
            'title': 'Test Quiz',
            'total_marks': '10',
            'time_limit': '30'
        })
        self.assertEqual(resp.status_code, 302)  # Redirect after creation

        quiz = Quiz.objects.filter(title='Test Quiz', teacher=self.teacher_profile).first()
        self.assertIsNotNone(quiz)

        # Add question
        resp = self.client.post(f'/quizzes/{quiz.id}/add-question/', {
            'text': 'What is 2+2?',
            'option_a': '3',
            'option_b': '4',
            'option_c': '5',
            'option_d': '6',
            'correct_option': 'B'
        })
        self.assertEqual(resp.status_code, 302)

        question = Question.objects.filter(quiz=quiz, text='What is 2+2?').first()
        self.assertIsNotNone(question)
        self.assertEqual(question.correct_option, 'B')

    def test_teacher_access_restricted_pages(self):
        # Without login, should redirect
        resp = self.client.get('/dashboard/teacher/')
        self.assertEqual(resp.status_code, 302)

        # Login as student, should redirect to student dashboard
        self.client.login(username='student_test', password='pass')
        resp = self.client.get('/dashboard/teacher/')
        self.assertEqual(resp.status_code, 302)  # Redirects to student dashboard

    def test_teacher_course_and_subject_visibility(self):
        self.client.login(username='teacher_test', password='pass')

        # Check quiz create page shows subjects
        resp = self.client.get('/quizzes/create/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Subject')

        # Check attendance page shows course
        resp = self.client.get('/attendance/mark/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Course')

        # Check marks page shows subjects
        resp = self.client.get('/marks/enter/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Test Subject')