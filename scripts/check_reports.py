import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
import django
django.setup()
from django.test import Client
c = Client()
r = c.get('/reports/attendance/')
print('Status', r.status_code)
print('Redirected to:', r.url if hasattr(r,'url') else None)
print(r.content.decode()[:1000])
