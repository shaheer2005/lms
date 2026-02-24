"""Helper to create a local `settings_mysql.py` that imports from `lms_core.settings` and overrides DATABASES.
Usage (example):
  setenv MYSQL_DATABASE=lms_db
  setenv MYSQL_USER=lms_user
  setenv MYSQL_PASSWORD=strong_password
  python scripts/prepare_mysql_settings.py
This writes `lms_core/settings_mysql.py`.
"""
import os
from textwrap import dedent

out = dedent(f"""
# Auto-generated local settings for MySQL. Do NOT commit secrets to VCS.
from .settings import *  # noqa

DATABASES = {{
    'default': {{
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('MYSQL_DATABASE', '{os.environ.get('MYSQL_DATABASE','lms_db')}'),
        'USER': os.environ.get('MYSQL_USER', '{os.environ.get('MYSQL_USER','lms_user')}'),
        'PASSWORD': os.environ.get('MYSQL_PASSWORD', '{os.environ.get('MYSQL_PASSWORD','strong_password')}'),
        'HOST': os.environ.get('MYSQL_HOST','127.0.0.1'),
        'PORT': os.environ.get('MYSQL_PORT','3306'),
        'OPTIONS': {{
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            'charset': 'utf8mb4',
        }},
    }},
}}
""")

os.makedirs('lms_core', exist_ok=True)
with open('lms_core/settings_mysql.py', 'w', encoding='utf-8') as f:
    f.write(out)
print('Wrote lms_core/settings_mysql.py')
