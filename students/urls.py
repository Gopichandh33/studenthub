
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/edit/<int:id>/', views.update_student, name='update_student'),
    path('students/delete/<int:id>/', views.delete_student, name='delete_student'),
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/add/', views.add_attendance, name='add_attendance'),
    path('attendance/edit/<int:id>/', views.update_attendance, name='update_attendance'),
    path('attendance/delete/<int:id>/', views.delete_attendance, name='delete_attendance'),
    path('schedules/', views.schedule_list, name='schedule_list'),
    path('schedules/add/', views.add_schedule, name='add_schedule'),
    path('schedules/edit/<int:id>/', views.update_schedule, name='update_schedule'),
    path('schedules/delete/<int:id>/', views.delete_schedule, name='delete_schedule'),
]
