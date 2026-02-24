from django.test import TestCase
from django.core.management import call_command
from apps.accounts.models import SeedAudit

class SeedAuditTests(TestCase):
    def test_seed_creates_audit_record(self):
        # Run with --force and --set-random-passwords to ensure CSV and audit created
        call_command('reset_seed_it_center', '--force', '--set-random-passwords')
        audit = SeedAudit.objects.first()
        self.assertIsNotNone(audit)
        self.assertEqual(audit.num_courses, 6)
        self.assertEqual(audit.num_teachers, 6)
        self.assertEqual(audit.num_students, 30)
        self.assertTrue(audit.csv_path.endswith('seeded_users.csv'))
