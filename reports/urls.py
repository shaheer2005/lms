from django.urls import path
from .views import (
    reports_index,
    attendance_report,
    marks_report,
    scholarship_report,
    export_attendance_csv,
    export_marks_csv,
    export_scholarships_csv,
)

urlpatterns = [
    path('', reports_index, name='reports_index'),
    path('attendance/', attendance_report, name='attendance_report'),
    path('attendance/export/', export_attendance_csv, name='attendance_export'),
    path('marks/', marks_report, name='marks_report'),
    path('marks/export/', export_marks_csv, name='marks_export'),
    path('scholarships/', scholarship_report, name='scholarship_report'),
    path('scholarships/export/', export_scholarships_csv, name='scholarships_export'),
]
