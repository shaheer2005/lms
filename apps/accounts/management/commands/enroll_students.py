from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.courses.models import Course
from apps.accounts.models import StudentProfile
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
    for _ in range(20):
        suffix = str(random.randint(100, 999))
        uname = f"{base}{suffix}"
        if not User.objects.filter(username=uname).exists():
            return uname
    # fallback
    return base + str(random.randint(1000, 9999))


def make_student_id(course_id):
    return f"S{course_id}{random.randint(1000,9999)}"


class Command(BaseCommand):
    help = "Enroll up to 3 students per course with Islamic names and output credentials"

    def handle(self, *args, **options):
        created = []
        names_pool = ISLAMIC_NAMES[:]
        courses = Course.objects.all()
        if not courses.exists():
            self.stdout.write(self.style.WARNING('No courses found.'))
            return

        for course in courses:
            current_count = StudentProfile.objects.filter(course=course).count()
            needed = max(0, 3 - current_count)
            self.stdout.write(f"Course {course.id}: {course.name} - currently {current_count} students, need {needed}")
            for _ in range(needed):
                if not names_pool:
                    names_pool = ISLAMIC_NAMES[:]
                name = names_pool.pop(0)
                username = make_username(name)
                password = User.objects.make_random_password(10)
                user = User.objects.create_user(username=username, password=password)
                # ensure role exists on user model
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
                    'course_id': course.id,
                    'course_name': course.name,
                    'student_id': sid,
                })
                self.stdout.write(self.style.SUCCESS(f"Created student {username} for course {course.name}"))

        # write CSV
        outpath = 'generated_student_credentials.csv'
        with open(outpath, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['username','password','full_name','student_id','course_id','course_name'])
            w.writeheader()
            for r in created:
                w.writerow(r)

        self.stdout.write(self.style.SUCCESS(f"Created {len(created)} students. Credentials saved to {outpath}"))