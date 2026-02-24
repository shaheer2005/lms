from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Exam, StudentMark

admin.site.register(Exam)
admin.site.register(StudentMark)
