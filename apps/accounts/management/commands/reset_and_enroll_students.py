from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from apps.courses.models import Course
from apps.accounts.models import StudentProfile, TeacherProfile
import random
import csv

User = get_user_model()

ISLAMIC_NAMES = [
    "Aisha", "Fatima", "Zainab", "Amina", "Maryam",
    "Yusuf", "Ibrahim", "Muhammad", "Ali", "Hassan",
    "Hussain", "Omar", "Uthman", "Umar", "Bilal",
    "Abdullah", "Khadija", "Asma", "Saeed", "Nadia"
]


def make_username(base):
    base = ''.join(ch for ch in base.lower() if ch.isalnum())
    for _ in range(50):
        suffix = str(random.randint(100, 999))
        uname = f"{base}{suffix}"
        if not User.objects.filter(username=uname).exists():
            return uname
    return base + str(random.randint(1000, 9999))


def make_student_id(course_id):
    return f"S{course_id}{random.randint(1000,9999)}"


class Command(BaseCommand):
    help = "Remove existing students, assign teachers to courses, create 3 students per course, export credentials"

    def handle(self, *args, **options):
        created = []

        # 1) Remove existing student profiles and their user accounts
        self.stdout.write('Removing existing student users and profiles...')
        student_profiles = StudentProfile.objects.select_related('user').all()
        removed_count = 0
        for sp in student_profiles:
            u = sp.user
            try:
                if getattr(u, 'is_superuser', False):
                    continue
            except Exception:
                pass
            # delete user will cascade-delete StudentProfile
            username = u.username
            u.delete()
            removed_count += 1
            self.stdout.write(self.style.WARNING(f'Deleted student user {username}'))

        self.stdout.write(self.style.SUCCESS(f'Removed {removed_count} student users.'))

        # 2) Assign teachers to courses (round-robin). If no teacher users found, do nothing.
        self.stdout.write('Assigning teachers to courses...')
        teachers = list(User.objects.filter(role='TEACHER'))
        if not teachers:
            self.stdout.write(self.style.WARNING('No users with role TEACHER found. Courses will not be assigned a teacher.'))
        courses = list(Course.objects.all())
        if courses and teachers:
            for idx, course in enumerate(courses):
                t = teachers[idx % len(teachers)]
                course.instructor = t
                course.save()
                # ensure TeacherProfile exists
                try:
                    TeacherProfile.objects.get_or_create(user=t)
                except Exception:
                    pass
                self.stdout.write(self.style.SUCCESS(f'Assigned instructor {t.username} to course {course.name}'))
        else:
            self.stdout.write('No courses or no teachers to assign.')

        # 3) Create 3 new students per course
        self.stdout.write('Creating new students for each course...')
        name_pool = ISLAMIC_NAMES[:]
        for course in courses:
            for i in range(3):
                if not name_pool:
                    name_pool = ISLAMIC_NAMES[:]
                name = name_pool.pop(0)
                username = make_username(name + str(random.randint(0,999)))
                password = get_random_string(10)
                user = User.objects.create_user(username=username, password=password)
                try:
                    user.role = 'STUDENT'
                    user.save()
                except Exception:
                    pass
                sid = make_student_id(course.id)
                StudentProfile.objects.create(user=user, student_id=sid, course=course)
                created.append({
                    'username': username,
                    'password': password,
                    'full_name': name,
                    'student_id': sid,
                    'course_id': course.id,
                    'course_name': course.name,
                })
                self.stdout.write(self.style.SUCCESS(f'Created student {username} for course {course.name}'))

        # 4) Export credentials
        outpath = 'generated_student_credentials.csv'
        with open(outpath, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['username','password','full_name','student_id','course_id','course_name'])
            w.writeheader()
            for r in created:
                w.writerow(r)

        self.stdout.write(self.style.SUCCESS(f'Created {len(created)} students. Credentials saved to {outpath}'))

        # Update todo statuses via stdout (the manage_todo_list tool is used externally earlier)
        return
