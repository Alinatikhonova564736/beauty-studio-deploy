from django.urls import path
from . import views

urlpatterns = [
    # Аутентификация
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Профиль
    path('profile/', views.profile_view, name='profile'),

    # Факультеты
    path('departments/', views.department_list, name='department_list'),
    path('departments/create/', views.department_create, name='department_create'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # Курсы
    path('courses/', views.course_list, name='course_list'),
    path('courses/create/', views.course_create, name='course_create'),
    path('courses/<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('courses/<int:pk>/delete/', views.course_delete, name='course_delete'),

    # Группы
    path('groups/', views.academic_group_list, name='academic_group_list'),
    path('groups/create/', views.academic_group_create, name='academic_group_create'),
    path('groups/<int:pk>/edit/', views.academic_group_edit, name='academic_group_edit'),
    path('groups/<int:pk>/delete/', views.academic_group_delete, name='academic_group_delete'),

    # ДАШБОРДЫ (ПЗ 6)
    path('dashboards/overview/', views.dashboard_overview, name='dashboard_overview'),
    path('dashboards/departments/', views.dashboard_departments, name='dashboard_departments'),
    path('dashboards/math/', views.dashboard_math_analytics, name='dashboard_math_analytics'),
]