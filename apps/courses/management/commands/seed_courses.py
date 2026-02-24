from django.core.management.base import BaseCommand
from apps.courses.models import Course
from apps.accounts.models import TeacherProfile


class Command(BaseCommand):
    help = 'Seed 6 courses (3 MORNING, 3 EVENING) with max_students 20 and assign instructors/TAs if available.'

    def handle(self, *args, **options):
        names = [f"Course {i+1}" for i in range(6)]
        teachers = list(TeacherProfile.objects.all())
        instructor_idx = 0
        ta_idx = 0

        created = []
        for i, name in enumerate(names):
            shift = 'MORNING' if i < 3 else 'EVENING'
            course, created_flag = Course.objects.get_or_create(
                name=name,
                defaults={
                    'shift': shift,
                    'max_students': 20,
                }
            )

            # Update shift/max_students if it existed but differs
            changed = False
            if course.shift != shift:
                course.shift = shift
                changed = True
            if course.max_students != 20:
                course.max_students = 20
                changed = True

            # Assign instructor and TA if teachers exist
            if teachers:
                # round-robin assignment
                instructor = teachers[instructor_idx % len(teachers)].user
                ta = None
                if len(teachers) > 1:
                    ta = teachers[(ta_idx % len(teachers))].user
                course.instructor = instructor
                course.ta = ta
                instructor_idx += 1
                ta_idx += 1
                changed = True

            if changed:
                course.save()

            created.append((course, created_flag))

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))
        for course, created_flag in created:
            status = 'Created' if created_flag else 'Updated'
            self.stdout.write(f"{status}: {course.name} ({course.shift})")