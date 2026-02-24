from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

class Command(BaseCommand):
    help = 'Wipe students/teachers/courses/admins and create an admin, 6 courses (3 morning/3 evening), 6 teachers and 5 students per course. Use --force to skip confirmation.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Run without interactive confirmation')
        parser.add_argument('--set-random-passwords', action='store_true', help='Set random passwords for created users and save them to seeded_users.csv')
        parser.add_argument('--send-reset-emails', action='store_true', help='Send password reset emails to created users (requires email backend configured)')
        parser.add_argument('--admin-password', help='Set password for the admin user (default: adminpass123)')

    def handle(self, *args, **options):
        import secrets
        import csv
        import logging
        from django.utils.http import urlsafe_base64_encode
        from django.utils.encoding import force_bytes
        from django.contrib.auth.tokens import default_token_generator
        from django.template.loader import render_to_string
        from django.core.mail import send_mail
        from django.conf import settings

        logger = logging.getLogger(__name__)
        force = options.get('force')
        set_random = options.get('set_random_passwords')
        send_emails = options.get('send_reset_emails')
        admin_password = options.get('admin_password') or 'adminpass123'
        initiated_by = options.get('initiated_by')

        if not force:
            confirm = input("This will DELETE students, teachers, admins and courses. Type 'yes' to continue: ")
            if confirm.strip().lower() != 'yes':
                self.stdout.write(self.style.WARNING('Aborted by user'))
                return

        with transaction.atomic():
            from apps.accounts.models import StudentProfile, TeacherProfile
            from apps.courses.models import Course

            # Delete course assignments and courses
            Course.objects.all().delete()
            self.stdout.write(self.style.NOTICE('Deleted existing courses'))

            # Delete student and teacher profiles (and their users)
            # Delete Users with roles STUDENT, TEACHER, ADMIN
            deleted_users = User.objects.filter(role__in=['STUDENT', 'TEACHER', 'ADMIN'])
            deleted_count = deleted_users.count()
            deleted_users.delete()
            self.stdout.write(self.style.NOTICE(f'Deleted {deleted_count} users with roles STUDENT/TEACHER/ADMIN'))

            # Create one admin
            admin_user = User.objects.create(username='it_admin', role='ADMIN', is_staff=True, is_superuser=True, first_name='IT', last_name='Admin')
            admin_user.set_password(admin_password)
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: it_admin (password: {admin_password})'))
            logger.info('Created admin user: it_admin')

            # Teacher names (Muslim names)
            teacher_names = [
                ('ahmed_khan', 'Ahmed', 'Khan'),
                ('bilal_rahman', 'Bilal', 'Rahman'),
                ('faisal_ali', 'Faisal', 'Ali'),
                ('hassan_mir', 'Hassan', 'Mir'),
                ('ibrahim_saeed', 'Ibrahim', 'Saeed'),
                ('omar_farooq', 'Omar', 'Farooq'),
            ]

            teachers = []
            teacher_creds = []
            for username, first, last in teacher_names:
                u = User.objects.create(username=username, role='TEACHER', first_name=first, last_name=last, is_staff=True)
                if set_random:
                    tpass = secrets.token_urlsafe(8)
                    u.set_password(tpass)
                    teacher_creds.append((username, tpass, 'TEACHER'))
                else:
                    u.set_password('pass123')
                    teacher_creds.append((username, 'pass123', 'TEACHER'))
                u.save()
                TeacherProfile.objects.create(user=u)
                # Force password change on first login
                u.must_change_password = True
                u.save()
                teachers.append(u)
            self.stdout.write(self.style.SUCCESS('Created 6 teacher users'))

            # Courses: 3 morning, 3 evening with provided names
            morning = ['Graphic', 'Ecommerce', 'Data Science']
            evening = ['App Dev', 'Web Dev', 'Cybersecurity']
            course_names = [(n, 'MORNING') for n in morning] + [(n, 'EVENING') for n in evening]

            courses = []
            for i, (name, shift) in enumerate(course_names):
                c = Course.objects.create(name=name, shift=shift, max_students=20, instructor=teachers[i])
                courses.append(c)
            self.stdout.write(self.style.SUCCESS('Created 6 courses and assigned instructors'))

            # Student names pool (Muslim names)
            student_names = [
                'Aisha','Fatima','Zainab','Khadija','Maryam','Amina','Yumna','Sara','Noor','Hana',
                'Yusuf','Omar','Ali','Hassan','Hussain','Ibrahim','Abdullah','Zayd','Saad','Imran',
                'Sana','Nadia','Areeb','Bilal','Farah','Rania','Yasmin','Kareem','Karim','Rashid'
            ]

            sid = 1000
            sidx = 0
            student_creds = []
            for c in courses:
                for j in range(5):
                    name = student_names[sidx % len(student_names)]
                    sidx += 1
                    username = f"{name.lower()}_{c.name.lower().replace(' ', '_')}_{j+1}"
                    # ensure username unique
                    if User.objects.filter(username=username).exists():
                        username = f"{username}_{sid}"
                        sid += 1
                    u = User.objects.create(username=username, role='STUDENT', first_name=name)
                    if set_random:
                        spass = secrets.token_urlsafe(8)
                        u.set_password(spass)
                        student_creds.append((username, spass, 'STUDENT', c.name))
                    else:
                        u.set_password('pass123')
                        student_creds.append((username, 'pass123', 'STUDENT', c.name))
                    u.save()
                    StudentProfile.objects.create(user=u, student_id=f'S{sid}', course=c)
                    # Force password change on first login
                    u.must_change_password = True
                    u.save()
                    sid += 1
            self.stdout.write(self.style.SUCCESS('Created 30 students and enrolled 5 per course'))

            # write credentials to a CSV file for administrator to distribute
            csv_path = 'seeded_users.csv'
            with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['username', 'password', 'role', 'course'])
                writer.writerow(['it_admin', admin_password, 'ADMIN', ''])
                for u, p, r in teacher_creds:
                    writer.writerow([u, p, r, ''])
                for u, p, r, course in student_creds:
                    writer.writerow([u, p, r, course])
            self.stdout.write(self.style.SUCCESS(f'Wrote credentials to {csv_path}'))

            # record audit entry
            try:
                from apps.accounts.models import SeedAudit
                audit = SeedAudit.objects.create(
                    initiated_by=initiated_by,
                    num_teachers=len(teachers),
                    num_students=len(student_creds),
                    num_courses=len(courses),
                    options=('random_passwords' if set_random else 'default') + (',emails' if send_emails else ''),
                    csv_path=csv_path,
                    succeeded=True,
                    message='Seeder run via management command',
                )
                logger.info(f'Created SeedAudit id={audit.id}')
            except Exception:
                logger.exception('Failed to record SeedAudit')

            # optionally send password reset emails
            if send_emails:
                domain = getattr(settings, 'SITE_DOMAIN', 'localhost:8000')
                from apps.attendance.models import AdminNotification
                for username, pwd, role, *rest in ([('it_admin', admin_password, 'ADMIN')] + [(u,p,r,'') for u,p,r in teacher_creds] + student_creds):
                    try:
                        user = User.objects.get(username=username)
                    except User.DoesNotExist:
                        continue
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    token = default_token_generator.make_token(user)
                    reset_link = f'http://{domain}/reset/{uid}/{token}/'
                    context = {
                        'user': user,
                        'reset_link': reset_link,
                        'site_name': getattr(settings, 'SITE_NAME', 'LMS Demo'),
                    }
                    subject = render_to_string('registration/password_reset_subject.txt', context).strip()
                    html_message = render_to_string('registration/password_reset_email.html', context)
                    plain_message = f'Hello {user.first_name or user.username},\n\nUse the link to reset your password: {reset_link}\n\nIf you did not request this, contact the administrator.'
                    try:
                        sender = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@localhost')
                        recipients = [user.email] if user.email else []
                        if recipients:
                            send_mail(subject, plain_message, sender, recipients, html_message=html_message, fail_silently=False)
                            logger.info(f'Sent HTML password reset email to {username} (if email configured)')
                        else:
                            logger.info(f'No email address configured for user {username}; skipping send')
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f'Could not send email to {username}: {e}'))
                        logger.warning(f'Could not send email to {username}: {e}')
                self.stdout.write(self.style.SUCCESS('Attempted to send password reset emails (see output for any errors)'))

            # create an admin notification
            try:
                from apps.attendance.models import AdminNotification
                AdminNotification.objects.create(subject='Reset seed run', message=f'Reset seed was run by management command. Created admin: it_admin and {len(teachers)} teachers and {len(courses)*5} students.')
            except Exception:
                pass

            # ensure admin also forced to change password
            try:
                admin_user.must_change_password = True
                admin_user.save()
            except Exception:
                pass
