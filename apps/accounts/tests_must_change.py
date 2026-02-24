from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class MustChangePasswordTests(TestCase):
    def test_login_redirects_to_password_change_when_flag_set(self):
        user = User.objects.create_user(username='mustchange', password='oldpass', role='STUDENT')
        user.must_change_password = True
        user.save()
        # login
        resp = self.client.post(reverse('student_login'), {'username': 'mustchange', 'password': 'oldpass'})
        # should redirect to password_change
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('password_change'), resp['Location'])

    def test_after_change_flag_cleared(self):
        user = User.objects.create_user(username='mustchange2', password='oldpass', role='STUDENT')
        user.must_change_password = True
        user.save()
        self.client.login(username='mustchange2', password='oldpass')
        # post to password change view
        resp = self.client.post(reverse('password_change'), {'old_password': 'oldpass', 'new_password1': 'newpass123', 'new_password2': 'newpass123'})
        # after successful change, should redirect to done
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('password_change_done'), resp['Location'])
        user.refresh_from_db()
        self.assertFalse(user.must_change_password)
