from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from django.contrib.auth.views import PasswordChangeView as DjangoPasswordChangeView


class ForcePasswordChangeView(DjangoPasswordChangeView):
    """PasswordChangeView that clears the must_change_password flag on success."""
    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.request.user
        user.must_change_password = False
        user.save()
        return response


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _role_login(request, required_role=None, require_superuser=False, template='auth/login.html'):
    """Shared role-aware login helper with AJAX support."""
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is None:
            msg = "Invalid username or password"
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': [msg]}, status=400)
            messages.error(request, msg)
            return render(request, template)

        # enforce superuser or role
        if require_superuser and not user.is_superuser:
            msg = "You are not authorized to sign in here."
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': [msg]}, status=400)
            messages.error(request, msg)
            return render(request, template)

        if required_role and user.role != required_role:
            msg = "You are not authorized to sign in here."
            if _is_ajax(request):
                return JsonResponse({'success': False, 'errors': [msg]}, status=400)
            messages.error(request, msg)
            return render(request, template)

        login(request, user)

        # If the user must change their password, force them to do so immediately
        if getattr(user, 'must_change_password', False):
            change_url = reverse('password_change')
            if _is_ajax(request):
                return JsonResponse({'success': True, 'redirect': change_url})
            return redirect(change_url)

        # Determine redirect target
        if user.is_superuser:
            redirect_to = reverse('admin_dashboard')
        elif user.role == 'TEACHER':
            redirect_to = reverse('teacher_dashboard')
        elif user.role == 'STUDENT':
            redirect_to = reverse('student_dashboard')
        else:
            redirect_to = reverse('redirect_after_login')

        if _is_ajax(request):
            return JsonResponse({'success': True, 'redirect': redirect_to})

        return redirect(redirect_to)

    return render(request, template)


def login_view(request):
    return _role_login(request, template='auth/login.html')


def teacher_login_view(request):
    return _role_login(request, required_role='TEACHER', template='auth/login_teacher.html')


def student_login_view(request):
    return _role_login(request, required_role='STUDENT', template='auth/login_student.html')


from .ratelimit import rate_limit

@rate_limit(max_requests=5, window_seconds=300, prefix='admin-login', scope='ip')
def admin_login_view(request):
    return _role_login(request, require_superuser=True, template='auth/login_admin.html')


def logout_view(request):
    logout(request)
    return redirect('login')

from django.shortcuts import redirect

def redirect_after_login(request):
    user = request.user

    # Superuser first
    if user.is_superuser:
        return redirect('admin_dashboard')

    # Teacher profile (default related name)
    if getattr(user, 'teacherprofile', None):
        return redirect('teacher_dashboard')

    # Student profile - support both historical variants
    student = getattr(request.user, 'studentprofile', getattr(request.user, 'student_profile', None))
    if student:
        return redirect('student_dashboard')

    return redirect('login')
