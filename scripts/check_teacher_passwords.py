import os
import sys
import csv

# Ensure project root is on sys.path so Django settings module can be imported
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_core.settings')
import django
django.setup()

from django.contrib.auth import authenticate, get_user_model
User = get_user_model()

seed_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'seeded_users.csv')
results = []
reset_password = 'Teacher@123'

print('Using seed file:', seed_file)

def try_auth(username, password):
    user = authenticate(username=username, password=password)
    return user is not None

with open(seed_file, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        role = row.get('role','').strip().upper()
        if role == 'TEACHER':
            username = row.get('username').strip()
            seeded_pw = row.get('password','').strip()
            user = User.objects.filter(username=username).first()
            if not user:
                results.append({'username': username, 'status': 'MISSING_IN_DB'})
                print(username, '-> MISSING_IN_DB')
                continue
            # Test seeded password
            ok = try_auth(username, seeded_pw)
            if ok:
                results.append({'username': username, 'status': 'AUTH_OK', 'password_tested': seeded_pw})
                print(username, '-> AUTH_OK')
            else:
                # reset to known password
                user.set_password(reset_password)
                user.save()
                # verify new password works
                ok2 = try_auth(username, reset_password)
                results.append({'username': username, 'status': 'PASSWORD_RESET', 'new_password': reset_password, 'verify': ok2})
                print(username, '-> PASSWORD_RESET (verify=', ok2, ')')

print('\nSummary:')
for r in results:
    print(r)
