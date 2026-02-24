from django.contrib.auth import get_user_model
import csv

User = get_user_model()
rows = [('username','password')]
count = 0
for u in User.objects.filter(role='TEACHER'):
    u.set_password('pass123')
    u.must_change_password = True
    u.save()
    rows.append((u.username,'pass123'))
    count += 1

with open('teacher_credentials_reset.csv','w',newline='',encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerows(rows)

print(f'wrote {count} teachers to teacher_credentials_reset.csv')
