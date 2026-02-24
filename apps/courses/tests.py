from django.test import TestCase
from django.core.management import call_command
from apps.courses.models import Course


class SeedCoursesTests(TestCase):
    def test_seed_courses_creates_six_courses(self):
        # Run seed command
        call_command('seed_courses')
        courses = Course.objects.all().order_by('name')
        self.assertGreaterEqual(courses.count(), 6)

        morning = courses.filter(shift='MORNING').count()
        evening = courses.filter(shift='EVENING').count()

        # Expect at least 3 in each shift
        self.assertGreaterEqual(morning, 3)
        self.assertGreaterEqual(evening, 3)
