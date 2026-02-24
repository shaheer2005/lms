from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Create demo teacher, student, course, subject, exam, marks and quiz'

    def handle(self, *args, **options):
        from apps.accounts.models import StudentProfile, TeacherProfile
        from apps.courses.models import Course, Subject
        try:
            from marks.models import Exam, StudentMark
        except Exception:
            Exam = None
            StudentMark = None
        try:
            from quizzes.models import Quiz
        except Exception:
            Quiz = None
        try:
            from apps.enrollment.models import Enrollment
        except Exception:
            Enrollment = None

        # Create demo teacher
        teacher_user, created = User.objects.get_or_create(username='demo_teacher', defaults={'role': 'TEACHER'})
        if created:
            teacher_user.set_password('pass123')
            teacher_user.save()
            TeacherProfile.objects.create(user=teacher_user)
            self.stdout.write('Created demo_teacher')
        else:
            teacher_user.role = 'TEACHER'
            teacher_user.set_password('pass123')
            teacher_user.save()
            TeacherProfile.objects.get_or_create(user=teacher_user)
            self.stdout.write('Updated demo_teacher')

        # Create course & subject
        course, _ = Course.objects.get_or_create(name='DemoCourse', defaults={'shift': 'MORNING', 'max_students': 20, 'instructor': teacher_user})
        if course.instructor_id != teacher_user.id:
            course.instructor = teacher_user
            course.save()

        subject, _ = Subject.objects.get_or_create(name='DemoSubject', course=course)

        # Create demo student
        student_user, created = User.objects.get_or_create(username='demo_student', defaults={'role': 'STUDENT'})
        if created:
            student_user.set_password('pass123')
            student_user.save()
            StudentProfile.objects.create(user=student_user, student_id='DEMO1')
            self.stdout.write('Created demo_student')
        else:
            student_user.role = 'STUDENT'
            student_user.set_password('pass123')
            student_user.save()
            StudentProfile.objects.get_or_create(user=student_user, defaults={'student_id': 'DEMO1'})
            self.stdout.write('Updated demo_student')

        # Create exam & mark if marks app present
        if Exam and StudentMark:
            exam, _ = Exam.objects.get_or_create(subject=subject, exam_type='quiz', defaults={'total_marks': 50})
            student_profile = student_user.student_profile
            StudentMark.objects.update_or_create(student=student_profile, exam=exam, defaults={'obtained_marks': 42})
            self.stdout.write('Created exam and student mark')

        # Create active quiz
        if Quiz:
            teacher_profile = getattr(teacher_user, 'teacherprofile', None)
            quiz, _ = Quiz.objects.get_or_create(title='Demo Quiz', subject=subject, defaults={'is_active': True, 'total_marks': 10, 'teacher': teacher_profile})
            if not quiz.is_active:
                quiz.is_active = True
                quiz.save()
            self.stdout.write('Created demo quiz')

        # Create enrollment if model present
        if Enrollment:
            student_profile = student_user.student_profile
            Enrollment.objects.get_or_create(course=course, student=student_profile)
            self.stdout.write('Enrolled demo student into DemoCourse')

        self.stdout.write(self.style.SUCCESS('Demo seed complete. Credentials: demo_student / pass123'))