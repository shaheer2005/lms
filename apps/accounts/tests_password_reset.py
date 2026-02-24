from django.test import TestCase
from django.urls import reverse
from django.core import mail
from django.contrib.auth import get_user_model

User = get_user_model()

class PasswordResetTests(TestCase):
    def test_password_reset_sends_email(self):
        user = User.objects.create_user(username='reset_user', email='reset@example.com', password='pw123', role='STUDENT')
        url = reverse('password_reset')
        resp = self.client.post(url, {'email': 'reset@example.com'})
        # After posting, we should be redirected to password_reset_done
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Password reset', mail.outbox[0].subject)
