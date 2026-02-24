import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
import django
from django.urls import get_resolver

django.setup()
resolver = get_resolver()

def walk(patterns, prefix=''):
    for p in patterns:
        try:
            pat = prefix + str(p.pattern)
            if hasattr(p, 'url_patterns'):
                walk(p.url_patterns, pat)
            else:
                print(f"{repr(p.name):30} {pat}")
        except Exception as e:
            print('ERROR', e)

walk(resolver.url_patterns)
