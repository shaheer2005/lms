from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import StudentProfile

User = get_user_model()

class Command(BaseCommand):
    help = 'Reset App Dev student passwords to their original values from seeded_users.csv'

    def handle(self, *args, **options):
        # Original credentials from seeded_users.csv
        app_dev_credentials = {
            'ibrahim_app_dev_1': 'jH3E03Xjm24',
            'abdullah_app_dev_2': '2zvmcnyE96M',
            'zayd_app_dev_3': '6xhvOaK9wsA',
            'saad_app_dev_4': 'JVgbhiEfNJU',
            'imran_app_dev_5': 'aFrAgWuPYbM',
        }
        
        self.stdout.write(self.style.SUCCESS('App Dev Student Credentials:\n'))
        self.stdout.write('-' * 60)
        
        for username, password in app_dev_credentials.items():
            try:
                user = User.objects.get(username=username)
                user.set_password(password)
                user.save()
                
                student = StudentProfile.objects.get(user=user)
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ {username:20} | {password:15} (Student ID: {student.student_id})'
                    )
                )
            except User.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'✗ User not found: {username}')
                )
        
        self.stdout.write('\n' + self.style.SUCCESS('All passwords reset successfully!'))
