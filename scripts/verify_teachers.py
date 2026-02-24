from django.contrib.auth import get_user_modelfrom django.contrib.auth import get_user_model




    print(f"{u.username}: pass123_ok={u.check_password('pass123')}, must_change={getattr(u,'must_change_password',None)}")for u in User.objects.filter(role='TEACHER'):User = get_user_model()User = get_user_model()
for u in User.objects.filter(role='TEACHER'):
    print(f"{u.username}: ok_pass123={u.check_password('pass123')}, must_change={getattr(u,'must_change_password',None)}")
