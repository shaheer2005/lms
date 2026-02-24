from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.cache import cache
from apps.accounts.models import StudentProfile
from .models import StudentFee

User = get_user_model()

class PaymentAjaxTests(TestCase):
    def setUp(self):
        # Clear rate-limit cache to avoid cross-test interference
        cache.clear()
        self.user = User.objects.create_user(username='stu1', password='p', role='STUDENT')
        self.student = StudentProfile.objects.create(user=self.user, student_id='S99')
        self.fee = StudentFee.objects.create(student=self.student, total_fee=1000, paid_amount=200)

    def test_make_payment_ajax_success(self):
        self.client.login(username='stu1', password='p')
        url = reverse('make_payment')
        resp = self.client.post(url, {'amount': '200'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data.get('success'))
        self.assertIn('Payment successful', data.get('message',''))
        self.fee.refresh_from_db()
        self.assertEqual(self.fee.paid_amount, 400)

    def test_make_payment_ajax_invalid_amount(self):
        self.client.login(username='stu1', password='p')
        url = reverse('make_payment')
        resp = self.client.post(url, {'amount': '9999'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertIn('Invalid payment amount', ' '.join(data.get('errors', [])))

    def test_payment_rate_limit(self):
        self.client.login(username='stu1', password='p')
        url = reverse('make_payment')
        # Make 3 valid payments - should succeed
        for i in range(3):
            resp = self.client.post(url, {'amount': '10'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.json().get('success'))
        # 4th should be rate-limited
        resp2 = self.client.post(url, {'amount': '10'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp2.status_code, 429)
        self.assertFalse(resp2.json().get('success'))
        self.assertIn('Too many attempts', ' '.join(resp2.json().get('errors', [])))


class ScholarshipPageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='stu_fin', password='pw', role='STUDENT')
        self.student = StudentProfile.objects.create(user=self.user, student_id='SF1')
        self.client.login(username='stu_fin', password='pw')

    def test_apply_scholarship_page_includes_css_and_buttons(self):
        resp = self.client.get(reverse('apply_scholarship'))
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode('utf-8')
        self.assertIn('scholarship.css', content)
        self.assertIn('btn btn-success', content)
        self.assertIn('form-control', content)

    def test_apply_scholarship_ajax_validation_and_success(self):
        url = reverse('apply_scholarship')
        # invalid (empty reason)
        resp = self.client.post(url, {'reason': '', 'discount_percentage': '50'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertIn('Please provide a reason', ' '.join(data.get('errors', [])))

        # invalid discount
        resp = self.client.post(url, {'reason': 'Need support', 'discount_percentage': '150'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertIn('Please enter a valid discount', ' '.join(data.get('errors', [])))

        # success
        resp = self.client.post(url, {'reason': 'Need support', 'discount_percentage': '50'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data.get('success'))
        self.assertIn('submitted', data.get('message','').lower())

        # duplicate pending should return error
        resp = self.client.post(url, {'reason': 'Need again', 'discount_percentage': '10'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(resp.status_code, 400)
        data = resp.json()
        self.assertFalse(data.get('success'))
        self.assertIn('pending', ' '.join(data.get('errors', [])))
