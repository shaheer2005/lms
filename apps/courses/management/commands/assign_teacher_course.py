from django.core.management.base import BaseCommand, CommandError
from django.db.models import Count
from apps.accounts.models import User
from apps.courses.models import Course
import itertools


class Command(BaseCommand):
    help = 'Assign an instructor to a course. Use --all to assign all unassigned teachers. Use --dry-run to preview.'

    def add_arguments(self, parser):
        parser.add_argument('--username', help='Username of the teacher to assign')
        parser.add_argument('--course-id', type=int, help='ID of the course to assign')
        parser.add_argument('--all', action='store_true', dest='all', help='Assign all unassigned teachers')
        parser.add_argument('--dry-run', action='store_true', dest='dry_run', help='Do not persist changes, just show what would be done')

    def handle(self, *args, **options):
        course_id = options.get('course_id')
        dry_run = options.get('dry_run', False)
        do_all = options.get('all', False)
        username = options.get('username')

        if do_all:
            teachers = User.objects.filter(role='TEACHER').filter(instructor_courses__isnull=True).distinct()
            available_courses = list(Course.objects.filter(instructor__isnull=True))
            if not available_courses:
                self.stdout.write(self.style.WARNING('No available courses to assign'))
                return

            if not teachers:
                self.stdout.write(self.style.WARNING('No unassigned teachers found'))
                return

            if dry_run:
                self.stdout.write(self.style.NOTICE('Dry run: the following assignments would be made:'))

            course_cycle = itertools.cycle(available_courses)
            from apps.attendance.models import AdminNotification
            for t in teachers:
                c = next(course_cycle)
                if dry_run:
                    self.stdout.write(f'{t.username} -> {c.name} (id={c.id})')
                else:
                    c.instructor = t
                    c.save()
                    AdminNotification.objects.create(subject='Course assignment', message=f'Assigned {t.username} to {c.name}')
                    self.stdout.write(self.style.SUCCESS(f'Assigned {t.username} to course {c.name} (id={c.id})'))
            return

        # single assignment flow
        if not username:
            raise CommandError('Must provide --username unless using --all')

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f'No such user: {username}')

        # Validate teacher profile existence
        try:
            _ = user.teacherprofile
        except Exception:
            raise CommandError(f'User {username} does not have a TeacherProfile')

        course = None
        if course_id:
            try:
                course = Course.objects.get(id=course_id)
            except Course.DoesNotExist:
                raise CommandError(f'Course id {course_id} not found')
        else:
            course = Course.objects.filter(instructor__isnull=True).first() or Course.objects.first()

        if not course:
            raise CommandError('No course found to assign')

        if dry_run:
            self.stdout.write(self.style.NOTICE(f'Dry run: would assign {username} to course {course.name} (id={course.id})'))
            return

        course.instructor = user
        course.save()
        try:
            from apps.attendance.models import AdminNotification
            AdminNotification.objects.create(subject='Course assignment', message=f'Assigned {username} to {course.name}')
        except Exception:
            pass
        self.stdout.write(self.style.SUCCESS(f'Assigned {username} to course {course.name} (id={course.id})'))