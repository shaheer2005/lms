import os, django, csv
os.environ.setdefault('DJANGO_SETTINGS_MODULE','lms_core.settings')
django.setup()
from django.contrib.auth import get_user_model
User=get_user_model()
seed={}
try:
    with open('seeded_users.csv',newline='',encoding='utf-8') as f:
        r=csv.DictReader(f)
        for row in r:
            seed[row['username']]=row['password']
except Exception:
    pass

print('username,seed_password,password_matches_seed,password_matches_pass123,must_change_password')
for u in User.objects.filter(role='TEACHER'):
    username=u.username
    p_seed=seed.get(username,'')
    ok_seed = u.check_password(p_seed) if p_seed else False
    ok_pass123 = u.check_password('pass123')
    print(f"{username},{p_seed},{ok_seed},{ok_pass123},{getattr(u,'must_change_password',None)}")
