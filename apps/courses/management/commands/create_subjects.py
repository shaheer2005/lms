from django.core.management.base import BaseCommand
from apps.courses.models import Course, Subject


class Command(BaseCommand):
    help = 'Create default subjects for all courses'

    def handle(self, *args, **options):
        courses = Course.objects.all()
        
        # Define default subjects for each course
        default_subjects = {
            'App Dev': ['Mobile Development', 'Backend Development', 'Frontend Development'],
            'Cybersecurity': ['Network Security', 'Ethical Hacking', 'Security Protocols'],
            'Data Science': ['Machine Learning', 'Data Analysis', 'Statistics'],
            'Ecommerce': ['E-commerce Platform Design', 'Payment Systems', 'Customer Analytics'],
            'Graphic': ['UI/UX Design', 'Digital Illustration', 'Animation'],
            'Web Dev': ['Frontend Development', 'Backend Development', 'Web Frameworks'],
        }
        
        created_count = 0
        for course in courses:
            course_name = course.name
            if course_name in default_subjects:
                subject_names = default_subjects[course_name]
                for subject_name in subject_names:
                    subject, created = Subject.objects.get_or_create(
                        name=subject_name,
                        course=course
                    )
                    if created:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'✓ Created subject: {subject_name} for {course_name}'
                            )
                        )
                        created_count += 1
                    else:
                        self.stdout.write(
                            f'- Subject already exists: {subject_name} for {course_name}'
                        )
        
        self.stdout.write(
            self.style.SUCCESS(f'\nTotal subjects created: {created_count}')
        )
