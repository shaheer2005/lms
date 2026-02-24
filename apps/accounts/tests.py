from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.cache import cache
from apps.accounts.models import TeacherProfile, StudentProfile

User = get_user_model()

class LoginRoleTests(TestCase):
    def setUp(self):
        # create a teacher user
        self.teacher = User.objects.create_user(username='teach1', password='pass123', role='TEACHER')
        TeacherProfile.objects.create(user=self.teacher)

        # create a student user
        self.student = User.objects.create_user(username='stud1', password='pass123', role='STUDENT')
        StudentProfile.objects.create(user=self.student, student_id='S100')

        # admin user
        self.admin = User.objects.create_superuser(username='admin1', password='adminpass', email='admin@example.com')

    def test_teacher_can_login_on_teacher_page(self):
        url = reverse('teacher_login')
        resp = self.client.post(url, {'username': 'teach1', 'password': 'pass123'})
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('teacher_dashboard'), resp['Location'])

    def test_teacher_cannot_login_on_student_page(self):
        url = reverse('student_login')
        resp = self.client.post(url, {'username': 'teach1', 'password': 'pass123'}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'You are not authorized to sign in here.')

    def test_admin_login_requires_superuser(self):
        url = reverse('admin_login')
        # clear rate-limit cache to avoid interference
        cache.clear()
        # admin superuser should succeed (use separate IP to avoid rate-limit test interference)
        resp = self.client.post(url, {'username': 'admin1', 'password': 'adminpass'}, REMOTE_ADDR='198.51.100.1')
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('admin_dashboard'), resp['Location'])

        # student should be rejected
        resp2 = self.client.post(url, {'username': 'stud1', 'password': 'pass123'}, follow=True)
        self.assertEqual(resp2.status_code, 200)
        self.assertContains(resp2, 'You are not authorized to sign in here.')

    def test_admin_login_rate_limit(self):
        url = reverse('admin_login')
        # Attempt incorrect credentials repeatedly
        for i in range(5):
            resp = self.client.post(url, {'username': 'nope', 'password': 'wrong'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            # first 5 attempts may be 400 or 200 depending on behavior, but not 429
            self.assertNotEqual(resp.status_code, 429)
        # 6th attempt should be rate-limited
        resp2 = self.client.post(url, {'username': 'nope', 'password': 'wrong'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp2.status_code, 429)
        payload = resp2.json()
        self.assertFalse(payload.get('success'))
        self.assertIn('Too many attempts', ' '.join(payload.get('errors', [])))

    def test_teacher_ajax_login_success(self):
        url = reverse('teacher_login')
        resp = self.client.post(url, {'username': 'teach1', 'password': 'pass123'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data.get('success'))
        self.assertIn(reverse('teacher_dashboard'), data.get('redirect',''))

    def test_teacher_ajax_invalid_on_student_page(self):
        url = reverse('student_login')
        resp = self.client.post(url, {'username': 'teach1', 'password': 'pass123'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertTrue('not authorized' in ' '.join(data.get('errors',[])).lower())

    def test_redirect_after_login_student(self):
        """Ensure students are redirected to the student dashboard after login."""
        url = reverse('student_login')
        # login via POST to ensure session is properly set
        resp = self.client.post(url, {'username': 'stud1', 'password': 'pass123'})
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('student_dashboard'), resp['Location'])

    def test_create_student_management_command_creates_profile(self):
        from django.core.management import call_command
        # Ensure no user exists with this username first
        from django.contrib.auth import get_user_model
        User = get_user_model()
        User.objects.filter(username='stud_cmd').delete()
        # Run command
        call_command('create_student', '--username', 'stud_cmd', '--password', 'pw123', '--student-id', 'S200')
        user = User.objects.get(username='stud_cmd')
        self.assertEqual(user.role, 'STUDENT')
        # Ensure StudentProfile was created
        from apps.accounts.models import StudentProfile
        self.assertTrue(StudentProfile.objects.filter(user=user, student_id='S200').exists())

