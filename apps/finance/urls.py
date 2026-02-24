from django.urls import path
from .views import (
    admin_finance_dashboard,
    approve_scholarship,
    reject_scholarship,
    student_finance_dashboard,
    apply_scholarship,
    make_payment,
)

urlpatterns = [
    path("admin/finance/", admin_finance_dashboard, name="admin_finance"),
    path("admin/finance/approve/<int:pk>/", approve_scholarship, name="approve_scholarship"),
    path("admin/finance/reject/<int:pk>/", reject_scholarship, name="reject_scholarship"),
    path("student/finance/", student_finance_dashboard, name="student_finance"),
    path("student/finance/apply-scholarship/", apply_scholarship, name="apply_scholarship"),
    path("student/finance/pay/", make_payment, name="make_payment"),

]
