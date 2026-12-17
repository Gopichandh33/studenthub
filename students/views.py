
from django.shortcuts import render, redirect, get_object_or_404
from .access import roles_required, user_role, visible_students
from .models import Attendance, Schedule, Student
from .forms import AttendanceForm, RegistrationForm, ScheduleForm, StudentForm
from .models import UserProfile


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'students/landing.html')

    role = user_role(request.user)
    if role is None:
        return render(request, 'registration/account_pending.html', status=403)

    students = visible_students(request.user)
    total_students = students.count()
    total_departments = students.values('department').distinct().count()
    total_attendance = Attendance.objects.filter(student__in=students).count()
    total_schedules = Schedule.objects.filter(student__in=students).count()

    return render(
        request,
        'students/home.html',
        {
            'total_students': total_students,
            'total_departments': total_departments,
            'total_attendance': total_attendance,
            'total_schedules': total_schedules,
            'can_manage_students': role in (
                UserProfile.Role.ADMIN,
                UserProfile.Role.STAFF,
            ),
            'can_manage_attendance': role in (
                UserProfile.Role.ADMIN,
                UserProfile.Role.STAFF,
                UserProfile.Role.TEACHER,
            ),
        },
    )


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegistrationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return render(request, 'registration/signup_success.html')

    return render(request, 'registration/signup.html', {'form': form})


@roles_required(
    UserProfile.Role.ADMIN,
    UserProfile.Role.STAFF,
    UserProfile.Role.TEACHER,
    UserProfile.Role.STUDENT,
    UserProfile.Role.PARENT,
)
def student_list(request):
    role = user_role(request.user)
    students = visible_students(request.user).order_by('roll_number')
    return render(
        request,
        'students/student_list.html',
        {
            'students': students,
            'can_manage': role in (UserProfile.Role.ADMIN, UserProfile.Role.STAFF),
        },
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF)
def add_student(request):
    form = StudentForm(request.POST if request.method == 'POST' else None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('student_list')

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'title': 'Add Student'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF)
def update_student(request, id):
    student = get_object_or_404(Student, id=id)
    form = StudentForm(
        request.POST if request.method == 'POST' else None,
        instance=student,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('student_list')

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'title': 'Update Student'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF)
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        student.delete()
        return redirect('student_list')

    return render(request, 'students/student_confirm_delete.html', {
        'student': student
    })


@roles_required(
    UserProfile.Role.ADMIN,
    UserProfile.Role.STAFF,
    UserProfile.Role.TEACHER,
    UserProfile.Role.STUDENT,
    UserProfile.Role.PARENT,
)
def attendance_list(request):
    role = user_role(request.user)
    attendance_records = Attendance.objects.filter(
        student__in=visible_students(request.user),
    ).select_related('student').order_by('-date', 'student__roll_number')
    return render(
        request,
        'students/attendance_list.html',
        {
            'attendance_records': attendance_records,
            'can_manage': role in (
                UserProfile.Role.ADMIN,
                UserProfile.Role.STAFF,
                UserProfile.Role.TEACHER,
            ),
        },
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def add_attendance(request):
    form = AttendanceForm(request.POST if request.method == 'POST' else None)
    form.fields['student'].queryset = visible_students(request.user).order_by('roll_number')

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_form.html',
        {'form': form, 'title': 'Record attendance'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def update_attendance(request, id):
    attendance = get_object_or_404(
        Attendance,
        id=id,
        student__in=visible_students(request.user),
    )
    form = AttendanceForm(
        request.POST if request.method == 'POST' else None,
        instance=attendance,
    )
    form.fields['student'].queryset = visible_students(request.user).order_by('roll_number')

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_form.html',
        {'form': form, 'title': 'Update attendance'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def delete_attendance(request, id):
    attendance = get_object_or_404(
        Attendance,
        id=id,
        student__in=visible_students(request.user),
    )

    if request.method == 'POST':
        attendance.delete()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_confirm_delete.html',
        {'attendance': attendance},
    )


@roles_required(
    UserProfile.Role.ADMIN,
    UserProfile.Role.STAFF,
    UserProfile.Role.TEACHER,
    UserProfile.Role.STUDENT,
    UserProfile.Role.PARENT,
)
def schedule_list(request):
    role = user_role(request.user)
    schedules = Schedule.objects.filter(
        student__in=visible_students(request.user),
    ).select_related('student').order_by(
        'weekday',
        'start_time',
        'student__roll_number',
    )
    return render(
        request,
        'students/schedule_list.html',
        {
            'schedules': schedules,
            'can_manage': role in (
                UserProfile.Role.ADMIN,
                UserProfile.Role.STAFF,
                UserProfile.Role.TEACHER,
            ),
        },
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def add_schedule(request):
    form = ScheduleForm(request.POST if request.method == 'POST' else None)
    form.fields['student'].queryset = visible_students(request.user).order_by('roll_number')

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_form.html',
        {'form': form, 'title': 'Add schedule'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def update_schedule(request, id):
    schedule = get_object_or_404(
        Schedule,
        id=id,
        student__in=visible_students(request.user),
    )
    form = ScheduleForm(
        request.POST if request.method == 'POST' else None,
        instance=schedule,
    )
    form.fields['student'].queryset = visible_students(request.user).order_by('roll_number')

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_form.html',
        {'form': form, 'title': 'Update schedule'},
    )


@roles_required(UserProfile.Role.ADMIN, UserProfile.Role.STAFF, UserProfile.Role.TEACHER)
def delete_schedule(request, id):
    schedule = get_object_or_404(
        Schedule,
        id=id,
        student__in=visible_students(request.user),
    )

    if request.method == 'POST':
        schedule.delete()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_confirm_delete.html',
        {'schedule': schedule},
    )
