from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Reset admin password'

    def handle(self, *args, **options):
        admin_user = User.objects.get(username='it_admin')
        admin_user.set_password('adminpass123')
        admin_user.save()
        
        self.stdout.write(self.style.SUCCESS('✓ Admin credentials:'))
        self.stdout.write(self.style.SUCCESS('Username: it_admin'))
        self.stdout.write(self.style.SUCCESS('Password: adminpass123'))
