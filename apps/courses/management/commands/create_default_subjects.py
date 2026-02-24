from django.core.management.base import BaseCommand
from apps.courses.models import Course, Subject
from django.contrib.auth import get_user_model
from django.db.models import Q

class Command(BaseCommand):
    help = "Create a default subject for any course that has no subjects and list subjects for omar_farooq"

    def handle(self, *args, **options):
        created = []
        for c in Course.objects.all():
            if not Subject.objects.filter(course=c).exists():
                s = Subject.objects.create(name=f"{c.name} Core", course=c)
                created.append((s.id, s.name, c.id))
                self.stdout.write(self.style.SUCCESS(f"Created subject {s.name} for course {c.name}"))
        if not created:
            self.stdout.write('No new subjects needed.')

        User = get_user_model()
        try:
            u = User.objects.get(username='omar_farooq')
            subs = list(Subject.objects.filter(Q(course__instructor=u)|Q(course__ta=u)).values('id','name','course_id'))
            self.stdout.write(f"Subjects for omar_farooq: {subs}")
        except User.DoesNotExist:
            self.stdout.write('User omar_farooq not found.')
