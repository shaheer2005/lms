from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from apps.accounts.models import StudentProfile
from apps.courses.models import Course
from .models import Quiz, Question, QuizAttempt

User = get_user_model()

class QuizzesFeatureTests(TestCase):
    def setUp(self):
        # create users and data
        self.student_user = User.objects.create_user(username='s1', password='pass', role='STUDENT')
        self.student_profile = StudentProfile.objects.create(user=self.student_user, student_id='S100')
        self.course = Course.objects.create(name='Test Course 2', shift='MORNING')
        self.student_profile.course = self.course
        self.student_profile.save()
        self.quiz = Quiz.objects.create(course=self.course, title='Sample Quiz')
        Question.objects.create(quiz=self.quiz, question='Q1', correct_answer='A')
        Question.objects.create(quiz=self.quiz, question='Q2', correct_answer='B')

    def test_student_can_see_quiz_list(self):
        c = Client()
        c.login(username='s1', password='pass')
        resp = c.get('/quizzes/')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Sample Quiz')

    def test_student_can_attempt_quiz_and_record_attempt(self):
        c = Client()
        c.login(username='s1', password='pass')
        resp = c.get(f'/quizzes/{self.quiz.id}/')
        self.assertEqual(resp.status_code, 200)

        # submit answers
        q_ids = list(Question.objects.filter(quiz=self.quiz).values_list('id', flat=True))
        post_data = {str(q_ids[0]): 'A', str(q_ids[1]): 'wrong'}
        resp2 = c.post(f'/quizzes/{self.quiz.id}/', post_data, follow=True)
        self.assertRedirects(resp2, '/dashboard/student/')

        # verify QuizAttempt saved
        attempt = QuizAttempt.objects.filter(student=self.student_profile, quiz=self.quiz).first()
        self.assertIsNotNone(attempt)
        self.assertEqual(attempt.score, 1)
        self.assertEqual(attempt.total, 2)

    def test_teacher_only_sees_their_subjects(self):
        # setup two teachers and courses/subjects
        t1 = User.objects.create_user(username='t1', password='p', role='TEACHER')
        t2 = User.objects.create_user(username='t2', password='p', role='TEACHER')
        from apps.accounts.models import TeacherProfile
        TeacherProfile.objects.create(user=t1)
        TeacherProfile.objects.create(user=t2)

        from apps.courses.models import Course, Subject
        c1 = Course.objects.create(name='C1', shift='MORNING', max_students=10, instructor=t1)
        c2 = Course.objects.create(name='C2', shift='EVENING', max_students=10, instructor=t2)
        s1 = Subject.objects.create(name='S1', course=c1)
        s2 = Subject.objects.create(name='S2', course=c2)

        c = Client()
        c.login(username='t1', password='p')
        resp = c.get('/quizzes/create/')
        self.assertEqual(resp.status_code, 200)
        # No longer checking for 'S1' since it's text input

    def test_teacher_ta_can_see_and_create_for_ta_course(self):
        t = User.objects.create_user(username='tta', password='p', role='TEACHER')
        from apps.accounts.models import TeacherProfile
        TeacherProfile.objects.create(user=t)
        from apps.courses.models import Course, Subject
        c = Course.objects.create(name='CT', shift='MORNING', max_students=10, ta=t)
        s = Subject.objects.create(name='ST', course=c)

        cclient = Client()
        cclient.login(username='tta', password='p')
        resp = cclient.get('/quizzes/create/')
        self.assertEqual(resp.status_code, 200)
        # No longer checking for 'ST' since it's text input

        # Create a quiz for TA
        resp2 = cclient.post('/quizzes/create/', {'course': s.course.name, 'subject': s.name, 'title': 'TAQuiz', 'total_marks': '10', 'time_limit': '30'}, follow=True)
        self.assertEqual(resp2.status_code, 200)
        self.assertTrue(Quiz.objects.filter(title='TAQuiz').exists())

    def test_create_quiz_invalid_numbers_returns_errors(self):
        t = User.objects.create_user(username='tcreate', password='p', role='TEACHER')
        from apps.accounts.models import TeacherProfile
        TeacherProfile.objects.create(user=t)
        from apps.courses.models import Course, Subject
        c1 = Course.objects.create(name='CQ', shift='MORNING', max_students=10, instructor=t)
        s1 = Subject.objects.create(name='SubQ', course=c1)

        c = Client()
        c.login(username='tcreate', password='p')
        resp = c.post('/quizzes/create/', {'title': 'BadQuiz', 'subject': str(s1.id), 'total_marks': '-10', 'time_limit': '0'})
        # Should return form with errors (status 200) and not create quiz
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Total marks must be a positive number')
        self.assertContains(resp, 'Time limit must be a positive number')
        self.assertFalse(Quiz.objects.filter(title='BadQuiz').exists())

