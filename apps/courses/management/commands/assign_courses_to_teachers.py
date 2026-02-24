from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.courses.models import Course

User = get_user_model()


class Command(BaseCommand):
    help = 'Assign courses to teachers'

    def handle(self, *args, **options):
        # Get all teachers
        teachers = list(User.objects.filter(role='TEACHER').order_by('username'))
        courses = list(Course.objects.all().order_by('name'))

        if not teachers:
            self.stdout.write(self.style.ERROR('No teachers found'))
            return

        if not courses:
            self.stdout.write(self.style.ERROR('No courses found'))
            return

        self.stdout.write(f'Found {len(teachers)} teachers and {len(courses)} courses')
        self.stdout.write('Teachers:', self.style.SUCCESS)
        for teacher in teachers:
            self.stdout.write(f'  - {teacher.username}')
        
        self.stdout.write('\nCourses:', self.style.SUCCESS)
        for course in courses:
            self.stdout.write(f'  - {course.name} ({course.shift})')

        # Assign courses to teachers - one course per teacher, cycling through
        assignments = []
        for idx, course in enumerate(courses):
            teacher_idx = idx % len(teachers)
            teacher = teachers[teacher_idx]
            
            # Set instructor
            course.instructor = teacher
            
            # For TA, pick the next teacher in rotation (if different)
            if len(teachers) > 1:
                ta_idx = (idx + 1) % len(teachers)
                ta = teachers[ta_idx]
                course.ta = ta
            
            course.save()
            assignments.append((course, teacher, course.ta))
            
        self.stdout.write('\n' + self.style.SUCCESS('Assignments completed:'))
        for course, instructor, ta in assignments:
            ta_name = ta.username if ta else 'None'
            self.stdout.write(
                self.style.SUCCESS(
                    f'  ✓ {course.name} → Instructor: {instructor.username}, TA: {ta_name}'
                )
            )
        
        self.stdout.write(self.style.SUCCESS('\nAll courses assigned successfully!'))
