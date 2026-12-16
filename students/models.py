
from django.core.exceptions import ValidationError
from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField()
    department = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    def __str__(self):
        return self.name


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'
        EXCUSED = 'excused', 'Excused'

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices)
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('student', 'date'),
                name='unique_student_attendance_per_day',
            ),
        ]

    def __str__(self):
        return f'{self.student} - {self.date} - {self.get_status_display()}'


class Schedule(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='schedule_entries',
    )
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    subject = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    teacher = models.CharField(max_length=100, blank=True)
    room = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ('weekday', 'start_time')
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F('start_time')),
                name='schedule_end_after_start',
            ),
        ]

    def clean(self):
        super().clean()
        if not (
            self.student_id
            and self.weekday is not None
            and self.start_time
            and self.end_time
            and self.end_time > self.start_time
        ):
            return

        overlapping_schedules = Schedule.objects.filter(
            student_id=self.student_id,
            weekday=self.weekday,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        )
        if self.pk:
            overlapping_schedules = overlapping_schedules.exclude(pk=self.pk)
        if overlapping_schedules.exists():
            raise ValidationError({
                'start_time': 'This time overlaps another schedule for this student.'
            })

    def __str__(self):
        return f'{self.student} - {self.subject} ({self.get_weekday_display()})'

