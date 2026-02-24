import os
import time
import unittest
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import TeacherProfile

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    # prefer webdriver-manager to automatically install driver if available
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        WEBDRIVER_MANAGER = True
    except Exception:
        ChromeDriverManager = None
        WEBDRIVER_MANAGER = False
except Exception:
    webdriver = None
    ChromeDriverManager = None
    WEBDRIVER_MANAGER = False

User = get_user_model()

@unittest.skipUnless(webdriver is not None and os.environ.get('RUN_E2E') == '1', 'E2E tests disabled (requires Selenium and RUN_E2E=1)')
class AttendanceE2ETests(StaticLiveServerTestCase):
    host = '127.0.0.1'

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        opts = ChromeOptions()
        opts.add_argument('--headless=new')
        opts.add_argument('--no-sandbox')
        opts.add_argument('--disable-dev-shm-usage')
        # Use webdriver-manager to install driver if available
        if WEBDRIVER_MANAGER and ChromeDriverManager is not None:
            # use selenium Service with webdriver-manager
            try:
                from selenium.webdriver.chrome.service import Service
                service = Service(ChromeDriverManager().install())
                cls.browser = webdriver.Chrome(service=service, options=opts)
            except Exception:
                cls.browser = webdriver.Chrome(options=opts)
        else:
            cls.browser = webdriver.Chrome(options=opts)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, 'browser', None):
            cls.browser.quit()
        super().tearDownClass()

    def setUp(self):
        self.teacher_user = User.objects.create_user(username='e2e_teacher', password='p', role='TEACHER')
        TeacherProfile.objects.create(user=self.teacher_user)

    def test_request_assignment_flow(self):
        # Login
        self.browser.get(self.live_server_url + reverse('teacher_login'))
        time.sleep(0.5)
        self.browser.find_element(By.NAME, 'username').send_keys('e2e_teacher')
        self.browser.find_element(By.NAME, 'password').send_keys('p')
        # Submit the login form via regular POST to ensure session cookie is set (bypass AJAX handler)
        self.browser.execute_script("document.querySelector('form').submit();")
        time.sleep(1)

        # Visit attendance mark (should see request button)
        self.browser.get(self.live_server_url + reverse('attendance:mark_attendance'))
        # Wait for either the no-course message or the attendance form
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        try:
            WebDriverWait(self.browser, 6).until(EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Request Course Assignment')]")))
        except Exception:
            # If button didn't appear, dump page for debugging
            print('PAGE SOURCE:\n', self.browser.page_source[:1000])
            self.fail('Request button not found on attendance page')

        btn = self.browser.find_element(By.XPATH, "//button[contains(., 'Request Course Assignment')]")
        btn.click()
        # Fill note and submit
        textarea = WebDriverWait(self.browser, 4).until(EC.presence_of_element_located((By.NAME, 'note')))
        textarea.send_keys('Please assign me E2E')
        submit = self.browser.find_element(By.XPATH, "//form//button[contains(., 'Request Course Assignment')]")
        submit.click()
        # Wait for success message in ajax-messages
        WebDriverWait(self.browser, 6).until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, '.ajax-messages'), 'Assignment request submitted'))
        body = self.browser.page_source
        self.assertIn('Assignment request submitted', body)
