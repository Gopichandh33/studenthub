from django.contrib import admin
from .models import Attendance, Schedule, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'name', 'email', 'department')
    search_fields = ('roll_number', 'name', 'email', 'department')
    ordering = ('roll_number',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('date', 'student', 'status')
    list_filter = ('date', 'status')
    search_fields = ('student__roll_number', 'student__name')
    list_select_related = ('student',)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('student', 'weekday', 'subject', 'start_time', 'end_time', 'room')
    list_filter = ('weekday', 'subject')
    search_fields = ('student__roll_number', 'student__name', 'subject', 'teacher')
    list_select_related = ('student',)
