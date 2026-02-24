from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Run all seeding commands (courses + demo data)'

    def handle(self, *args, **options):
        call_command('seed_courses')
        call_command('seed_demo')
        self.stdout.write(self.style.SUCCESS('All seed commands completed.'))
