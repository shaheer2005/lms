#!/usr/bin/env python
"""Reset all teacher and student passwords to random secure values."""
import os
import django 
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_core.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
import csv

User = get_user_model()

# Reset all TEACHER passwords
teachers = User.objects.filter(role='TEACHER')
teacher_creds = []

print("Resetting teacher passwords...")
for teacher in teachers:
    new_password = get_random_string(12)
    teacher.set_password(new_password)
    teacher.save()
    teacher_creds.append({
        'username': teacher.username,
        'password': new_password,
        'role': 'TEACHER',
        'full_name': teacher.get_full_name() or teacher.username,
    })
    print(f"  ✓ {teacher.username}")

# Reset all STUDENT passwords  
students = User.objects.filter(role='STUDENT')
student_creds = []

print("\nResetting student passwords...")
for student in students:
    new_password = get_random_string(12)
    student.set_password(new_password)
    student.save()
    profile = getattr(student, 'student_profile', None)
    student_creds.append({
        'username': student.username,
        'password': new_password,
        'role': 'STUDENT',
        'full_name': student.get_full_name() or student.username,
        'student_id': profile.student_id if profile else '',
    })
    print(f"  ✓ {student.username}")

# Write credentials to CSV
csv_file = 'reset_credentials_SECURE.csv'
all_creds = teacher_creds + student_creds

with open(csv_file, 'w', newline='', encoding='utf-8') as f:
    fieldnames = ['username', 'password', 'role', 'full_name', 'student_id'] 
    writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(all_creds)

print(f"\n✅ Credentials saved to: {csv_file}")
print(f"   Total users reset: {teachers.count() + students.count()}")
print(f"   Teachers: {teachers.count()}")
print(f"   Students: {students.count()}")
print("\n⚠️  IMPORTANT: Keep this file secure and distribute passwords privately!")
