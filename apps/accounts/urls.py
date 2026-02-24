from django.urls import path
from . import views
from .views import redirect_after_login, ForcePasswordChangeView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('login/teacher/', views.teacher_login_view, name='teacher_login'),
    path('login/student/', views.student_login_view, name='student_login'),
    path('login/admin/', views.admin_login_view, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('redirect/', redirect_after_login, name='redirect_after_login'),

    # Password reset flows
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),

    # Password change for logged in users
    path('password-change/', ForcePasswordChangeView.as_view(template_name='registration/password_change_form.html', success_url='/password-change/done/', extra_context={'require_change': True}), name='password_change'),
    path('password-change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='registration/password_change_done.html'), name='password_change_done'),
]
