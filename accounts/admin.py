from django.contrib import admin
from .models import AcademicGroup, Course, Department, StudentProfile

# Регистрация модели AcademicGroup
@admin.register(AcademicGroup)
class AcademicGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'department')
    list_filter = ('department',)
    search_fields = ('name',)

# Если другие модели еще не зарегистрированы, добавьте их тоже:
# @admin.register(Department)
# class DepartmentAdmin(admin.ModelAdmin):
#     pass

# @admin.register(Course)
# class CourseAdmin(admin.ModelAdmin):
#     pass

# @admin.register(StudentProfile)
# class StudentProfileAdmin(admin.ModelAdmin):
#     passurses',)