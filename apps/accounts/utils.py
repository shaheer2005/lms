from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied

def is_admin(user):
    return user.is_superuser

def is_teacher(user):
    return hasattr(user, 'teacherprofile')

def is_student(user):
    return hasattr(user, 'student_profile')
