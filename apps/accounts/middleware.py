from django.shortcuts import redirect
from django.urls import reverse

class ForcePasswordChangeMiddleware:
    """Redirect users to password change page if they must change password."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        user = getattr(request, 'user', None)
        if not user or not user.is_authenticated:
            return None

        # paths allowed even if must_change_password
        allowed = [
            reverse('password_change'),
            reverse('password_change_done'),
            reverse('logout'),
            reverse('login'),
            reverse('password_reset'),
            reverse('password_reset_done'),
            reverse('password_reset_confirm', kwargs={'uidb64':'uidb64','token':'token'}) if False else None,
        ]

        # Allow admin site access (so admins can change) - optional
        if request.path.startswith('/admin/'):
            return None

        if user.must_change_password and request.path not in [p for p in allowed if p]:
            return redirect('password_change')

        return None