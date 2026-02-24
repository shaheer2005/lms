from django.core.management.base import BaseCommand
from apps.accounts.models import User, TeacherProfile


class Command(BaseCommand):
    help = 'Create or update a teacher user and corresponding TeacherProfile.'

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True, help='Username for the teacher')
        parser.add_argument('--password', required=True, help='Password for the teacher')
        parser.add_argument('--is-ta', action='store_true', dest='is_ta', help='Mark as TA instead of instructor')

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        is_ta = options['is_ta']

        user, created = User.objects.get_or_create(username=username, defaults={'role': 'TEACHER'})
        if created:
            user.set_password(password)
            user.role = 'TEACHER'
            user.save()
            TeacherProfile.objects.create(user=user, is_ta=is_ta)
            self.stdout.write(self.style.SUCCESS(f'Created teacher user {username}'))
        else:
            # Update existing user to ensure role/profile/password are correct
            user.role = 'TEACHER'
            user.set_password(password)
            user.save()
            profile, prof_created = TeacherProfile.objects.get_or_create(user=user, defaults={'is_ta': is_ta})
            if not prof_created:
                profile.is_ta = is_ta
                profile.save()
            self.stdout.write(self.style.SUCCESS(f'Updated teacher user {username}'))
