from django.contrib import admin
from .models import Student, Subject, Grade


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display  = ('roll_number', 'name', 'department', 'semester', 'email')
    search_fields = ('roll_number', 'name', 'email')
    list_filter   = ('department', 'semester')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display  = ('code', 'name', 'department', 'semester', 'credits')
    search_fields = ('code', 'name')
    list_filter   = ('department', 'semester')


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display  = ('student', 'subject', 'marks', 'grade', 'exam_type', 'academic_year')
    search_fields = ('student__name', 'student__roll_number', 'subject__code')
    list_filter   = ('grade', 'exam_type', 'academic_year')
    readonly_fields = ('grade',)
