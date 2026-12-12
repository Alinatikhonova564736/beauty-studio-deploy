# accounts/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Avg
from .models import Department, Course, AcademicGroup
from .forms import DepartmentForm, CourseForm, AcademicGroupForm
import json


# ==================== СТАРЫЕ ПРЕДСТАВЛЕНИЯ ИЗ ПЗ 5 ====================

def register_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('profile')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('profile')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
    return redirect('profile')


@login_required
def profile_view(request):
    total_departments = Department.objects.count()
    total_groups = AcademicGroup.objects.count()
    total_courses = Course.objects.count()
    context = {
        'total_departments': total_departments,
        'total_groups': total_groups,
        'total_courses': total_courses,
    }
    return render(request, 'profile.html', context)


@login_required
def department_list(request):
    departments = Department.objects.all()
    query = request.GET.get('q', '')
    if query:
        departments = departments.filter(name__icontains=query)
    return render(request, 'department_list.html', {
        'departments': departments,
        'query': query,
    })


@login_required
def department_create(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'form.html', {'form': form, 'title': 'Добавить факультет'})


@login_required
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'form.html', {'form': form, 'title': 'Редактировать факультет'})


@login_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        return redirect('department_list')
    return render(request, 'confirm_delete.html', {'object': department})


@login_required
def course_list(request):
    courses = Course.objects.select_related('department').all()
    query = request.GET.get('q', '')
    if query:
        courses = courses.filter(name__icontains=query)
    return render(request, 'course_list.html', {
        'courses': courses,
        'query': query,
    })


@login_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(request, 'form.html', {'form': form, 'title': 'Добавить курс'})


@login_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm(instance=course)
    return render(request, 'form.html', {'form': form, 'title': 'Редактировать курс'})


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        return redirect('course_list')
    return render(request, 'confirm_delete.html', {'object': course})


@login_required
def academic_group_list(request):
    groups = AcademicGroup.objects.select_related('department').all()
    query = request.GET.get('q', '')
    if query:
        groups = groups.filter(name__icontains=query)
    return render(request, 'academic_group_list.html', {
        'groups': groups,
        'query': query,
    })


@login_required
def academic_group_create(request):
    if request.method == 'POST':
        form = AcademicGroupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('academic_group_list')
    else:
        form = AcademicGroupForm()
    return render(request, 'form.html', {'form': form, 'title': 'Добавить группу'})


@login_required
def academic_group_edit(request, pk):
    group = get_object_or_404(AcademicGroup, pk=pk)
    if request.method == 'POST':
        form = AcademicGroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            return redirect('academic_group_list')
    else:
        form = AcademicGroupForm(instance=group)
    return render(request, 'form.html', {'form': form, 'title': 'Редактировать группу'})


@login_required
def academic_group_delete(request, pk):
    group = get_object_or_404(AcademicGroup, pk=pk)
    if request.method == 'POST':
        group.delete()
        return redirect('academic_group_list')
    return render(request, 'confirm_delete.html', {'object': group})


# ==================== НОВЫЕ ПРЕДСТАВЛЕНИЯ ДЛЯ ДАШБОРДОВ (ПЗ 6) ====================

# ==================== ДАШБОРДЫ (ПЗ 6) ====================

# ==================== ДАШБОРДЫ (ПЗ 6) ====================

@login_required
def dashboard_overview(request):
    """Дашборд 1: Общий обзор системы"""
    context = {
        'total_departments': Department.objects.count(),
        'total_groups': AcademicGroup.objects.count(),
        'total_courses': Course.objects.count(),
        'total_students': User.objects.count(),
    }
    return render(request, 'dashboards/overview.html', context)


@login_required
def dashboard_departments(request):
    """Дашборд 2: Аналитика факультетов + фильтр"""
    departments = Department.objects.annotate(
        groups_count=Count('academicgroup'),
        courses_count=Count('courses'),           # ← courses (с s!)
        students_count=Count('students', distinct=True),
    ).order_by('-groups_count')

    selected_dept = request.GET.get('dept_id')
    if selected_dept:
        departments = departments.filter(id=selected_dept)

    chart_data = {
        'labels': [d.name for d in departments],
        'groups': [d.groups_count for d in departments],
        'courses': [d.courses_count for d in departments],
        'students': [d.students_count for d in departments],
    }

    context = {
        'departments': departments,
        'chart_data': chart_data,
        'all_departments': Department.objects.all(),
        'selected_dept': selected_dept,
    }
    return render(request, 'dashboards/departments.html', context)


@login_required
def dashboard_math_analytics(request):
    """Дашборд 3: Студенты и курсы (аналитика)"""
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = total_users - active_users

    # Топ факультетов по курсам
    top_dept_by_courses = Department.objects.annotate(
        courses_count=Count('courses')
    ).order_by('-courses_count').first()

    # Топ факультетов по группам
    top_dept_by_groups = Department.objects.annotate(
        groups_count=Count('academicgroup')
    ).order_by('-groups_count').first()

    # Студенты с группой и без (используем ПРАВИЛЬНОЕ имя academic_groups)
    students_with_group = User.objects.filter(academic_groups__isnull=False).distinct().count()
    students_without_group = total_users - students_with_group

    # Распределение курсов по факультетам
    courses_by_dept = Department.objects.annotate(
        courses_count=Count('courses')
    ).values('name', 'courses_count').order_by('-courses_count')

    pie_data = {
        'labels': ['С группой', 'Без группы'],
        'series': [students_with_group, students_without_group],
    }

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'students_with_group': students_with_group,
        'students_without_group': students_without_group,
        'top_dept_by_courses': top_dept_by_courses,
        'top_dept_by_groups': top_dept_by_groups,
        'courses_by_dept': json.dumps(list(courses_by_dept), ensure_ascii=False),
        'pie_data': pie_data,
    }
    return render(request, 'dashboards/math_analytics.html', context)