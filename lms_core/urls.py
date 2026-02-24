from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('login')),
    path('admin/', admin.site.urls),
    path('', include('apps.accounts.urls')),
    path('attendance/', include('apps.attendance.urls')),
    path('marks/', include('marks.urls')),
    path('quizzes/', include('quizzes.urls')),
    path('enrollment/', include('apps.enrollment.urls')),
    path('reports/', include('reports.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('finance/', include('apps.finance.urls')),
]
