from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
import csv

class Command(BaseCommand):
    help = 'Reset admin password and export credentials'

    def handle(self, *args, **options):
        User = get_user_model()
        pwd = get_random_string(12)
        
        try:
            u = User.objects.get(username='it_admin')
            u.set_password(pwd)
            u.save()
            self.stdout.write(self.style.SUCCESS('Admin password reset'))
        except User.DoesNotExist:
            self.stdout.write('Admin user not found')
            return
        
        with open('admin_credentials.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['username', 'password', 'email', 'access_url'])
            w.writerow(['it_admin', pwd, '', 'http://127.0.0.1:8000/admin/'])
        
        self.stdout.write(self.style.SUCCESS('Saved to admin_credentials.csv'))
        self.stdout.write(f'Username: it_admin')
        self.stdout.write(f'Password: {pwd}')
