from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('login/', auth_views.LoginView.as_view(template_name='portal/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('instructor/dashboard/', views.instructor_dashboard, name='instructor_dashboard'),
    path('enroll/', views.enroll_course, name='enroll_course'),
    path('withdraw/<int:enrollment_id>/', views.withdraw_course, name='withdraw_course'),
    path('session/toggle/<int:course_id>/', views.toggle_select_course, name='toggle_select_course'),
    path('session/enroll-all/', views.enroll_selected_courses, name='enroll_selected_courses'),
]
