from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import StudentProfile
from apps.courses.models import Course
from .models import Enrollment

User = get_user_model()

class EnrollmentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='student1', password='pass', role='STUDENT')
        self.student = StudentProfile.objects.create(user=self.user, student_id='S1')
        self.course = Course.objects.create(name='Test Course', shift='MORNING', max_students=1)

    def test_student_can_enroll(self):
        self.client.login(username='student1', password='pass')
        resp = self.client.get(reverse('course_list'))
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get(reverse('enroll_course', args=[self.course.id]))
        self.assertContains(resp, 'Enrolled successfully')
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_student_can_enroll_via_ajax(self):
        self.client.login(username='student1', password='pass')
        url = reverse('enroll_course', args=[self.course.id])
        resp = self.client.post(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data.get('success'))
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_enroll_fails_when_full(self):
        # Fill course
        other_user = User.objects.create_user(username='student2', password='pass', role='STUDENT')
        other = StudentProfile.objects.create(user=other_user, student_id='S2')
        Enrollment.objects.create(student=other, course=self.course)

        self.client.login(username='student1', password='pass')
        resp = self.client.get(reverse('enroll_course', args=[self.course.id]))
        self.assertContains(resp, 'Course is full')

    def test_enroll_fails_via_ajax_when_full(self):
        # Fill course
        other_user = User.objects.create_user(username='student2', password='pass', role='STUDENT')
        other = StudentProfile.objects.create(user=other_user, student_id='S2')
        Enrollment.objects.create(student=other, course=self.course)

        self.client.login(username='student1', password='pass')
        url = reverse('enroll_course', args=[self.course.id])
        resp = self.client.post(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertIn('Course is full', ' '.join(data.get('errors', [])))

    def test_course_list_shows_tba_for_missing_instructor(self):
        # Course with no instructor should render and show TBA
        course_no_instructor = Course.objects.create(name='NoInstructorCourse', shift='EVENING', max_students=10)
        self.client.login(username='student1', password='pass')
        resp = self.client.get(reverse('course_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('TBA', resp.content.decode())
