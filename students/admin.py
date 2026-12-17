from django.contrib import admin
from .models import (
    Attendance,
    GuardianLink,
    Schedule,
    Student,
    TeacherAssignment,
    UserProfile,
)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('roll_number', 'name', 'email', 'department', 'portal_user')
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


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'requested_role', 'role', 'status', 'created_at')
    list_filter = ('status', 'requested_role', 'role')
    search_fields = ('user__username', 'user__email')
    list_select_related = ('user',)
    readonly_fields = ('created_at',)


@admin.register(TeacherAssignment)
class TeacherAssignmentAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'student')
    search_fields = ('teacher__username', 'student__name', 'student__roll_number')
    list_select_related = ('teacher', 'student')


@admin.register(GuardianLink)
class GuardianLinkAdmin(admin.ModelAdmin):
    list_display = ('parent', 'student', 'relationship')
    search_fields = ('parent__username', 'student__name', 'student__roll_number')
    list_select_related = ('parent', 'student')
