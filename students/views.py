
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Attendance, Schedule, Student
from .forms import AttendanceForm, ScheduleForm, StudentForm


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'students/landing.html')

    total_students = Student.objects.count()
    total_departments = Student.objects.values('department').distinct().count()
    total_attendance = Attendance.objects.count()
    total_schedules = Schedule.objects.count()

    return render(
        request,
        'students/home.html',
        {
            'total_students': total_students,
            'total_departments': total_departments,
            'total_attendance': total_attendance,
            'total_schedules': total_schedules,
        },
    )


@login_required
def student_list(request):
    students = Student.objects.all().order_by('roll_number')
    return render(request, 'students/student_list.html', {'students': students})


@login_required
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


@login_required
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


@login_required
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        student.delete()
        return redirect('student_list')

    return render(request, 'students/student_confirm_delete.html', {
        'student': student
    })


@login_required
def attendance_list(request):
    attendance_records = Attendance.objects.select_related('student').order_by(
        '-date',
        'student__roll_number',
    )
    return render(
        request,
        'students/attendance_list.html',
        {'attendance_records': attendance_records},
    )


@login_required
def add_attendance(request):
    form = AttendanceForm(request.POST if request.method == 'POST' else None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_form.html',
        {'form': form, 'title': 'Record attendance'},
    )


@login_required
def update_attendance(request, id):
    attendance = get_object_or_404(Attendance, id=id)
    form = AttendanceForm(
        request.POST if request.method == 'POST' else None,
        instance=attendance,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_form.html',
        {'form': form, 'title': 'Update attendance'},
    )


@login_required
def delete_attendance(request, id):
    attendance = get_object_or_404(Attendance, id=id)

    if request.method == 'POST':
        attendance.delete()
        return redirect('attendance_list')

    return render(
        request,
        'students/attendance_confirm_delete.html',
        {'attendance': attendance},
    )


@login_required
def schedule_list(request):
    schedules = Schedule.objects.select_related('student').order_by(
        'weekday',
        'start_time',
        'student__roll_number',
    )
    return render(
        request,
        'students/schedule_list.html',
        {'schedules': schedules},
    )


@login_required
def add_schedule(request):
    form = ScheduleForm(request.POST if request.method == 'POST' else None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_form.html',
        {'form': form, 'title': 'Add schedule'},
    )


@login_required
def update_schedule(request, id):
    schedule = get_object_or_404(Schedule, id=id)
    form = ScheduleForm(
        request.POST if request.method == 'POST' else None,
        instance=schedule,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_form.html',
        {'form': form, 'title': 'Update schedule'},
    )


@login_required
def delete_schedule(request, id):
    schedule = get_object_or_404(Schedule, id=id)

    if request.method == 'POST':
        schedule.delete()
        return redirect('schedule_list')

    return render(
        request,
        'students/schedule_confirm_delete.html',
        {'schedule': schedule},
    )
