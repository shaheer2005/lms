from django.core.management.base import BaseCommand
from apps.accounts.models import User, StudentProfile
from apps.courses.models import Course


class Command(BaseCommand):
    help = 'Create or update a student user and corresponding StudentProfile.'

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True, help='Username for the student')
        parser.add_argument('--password', required=True, help='Password for the student')
        parser.add_argument('--student-id', dest='student_id', help='Optional student id')
        parser.add_argument('--course-id', dest='course_id', type=int, help='Optional course id to enroll student into')

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        student_id = options.get('student_id')
        course_id = options.get('course_id')

        user, created = User.objects.get_or_create(username=username, defaults={'role': 'STUDENT'})
        if created:
            user.set_password(password)
            user.role = 'STUDENT'
            user.save()
            profile = StudentProfile.objects.create(user=user, student_id=student_id or f"S_{user.id}")
            self.stdout.write(self.style.SUCCESS(f'Created student user {username}'))
        else:
            # Update existing user to ensure role/profile/password are correct
            user.role = 'STUDENT'
            user.set_password(password)
            user.save()
            profile, prof_created = StudentProfile.objects.get_or_create(user=user, defaults={'student_id': student_id or f"S_{user.id}"})
            if not prof_created and student_id:
                profile.student_id = student_id
                profile.save()
            self.stdout.write(self.style.SUCCESS(f'Updated student user {username}'))

        # Optionally assign to course
        if course_id:
            try:
                course = Course.objects.get(id=course_id)
                profile.course = course
                profile.save()
                self.stdout.write(self.style.SUCCESS(f'Assigned student {username} to course {course.name}'))
            except Course.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Course id {course_id} does not exist.'))
