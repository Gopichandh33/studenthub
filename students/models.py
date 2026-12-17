
from django.core.exceptions import ValidationError
from django.conf import settings
from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField()
    department = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    portal_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='student_record',
    )

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.portal_user_id and not UserProfile.objects.filter(
            user_id=self.portal_user_id,
            role=UserProfile.Role.STUDENT,
            status=UserProfile.Status.APPROVED,
        ).exists():
            raise ValidationError({
                'portal_user': 'Link only an approved student account.'
            })


class UserProfile(models.Model):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrator'
        STAFF = 'staff', 'Office staff'
        TEACHER = 'teacher', 'Teacher'
        STUDENT = 'student', 'Student'
        PARENT = 'parent', 'Parent / guardian'

    class RequestedRole(models.TextChoices):
        STAFF = 'staff', 'Office staff'
        TEACHER = 'teacher', 'Teacher'
        STUDENT = 'student', 'Student'
        PARENT = 'parent', 'Parent / guardian'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending approval'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='studenthub_profile',
    )
    requested_role = models.CharField(
        max_length=10,
        choices=RequestedRole.choices,
    )
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        blank=True,
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if self.status == self.Status.APPROVED and not self.role:
            raise ValidationError(
                {'role': 'Assign a role before approving this account.'}
            )

    def __str__(self):
        return f'{self.user} - {self.get_status_display()}'


class TeacherAssignment(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='studenthub_teacher_assignments',
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='teacher_assignments',
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('teacher', 'student'),
                name='unique_teacher_student_assignment',
            ),
        ]

    def clean(self):
        super().clean()
        if self.teacher_id and not UserProfile.objects.filter(
            user_id=self.teacher_id,
            role=UserProfile.Role.TEACHER,
            status=UserProfile.Status.APPROVED,
        ).exists():
            raise ValidationError({
                'teacher': 'Assign students only to an approved teacher account.'
            })

    def __str__(self):
        return f'{self.teacher} - {self.student}'


class GuardianLink(models.Model):
    parent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='studenthub_guardian_links',
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='guardian_links',
    )
    relationship = models.CharField(max_length=40, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('parent', 'student'),
                name='unique_guardian_student_link',
            ),
        ]

    def clean(self):
        super().clean()
        if self.parent_id and not UserProfile.objects.filter(
            user_id=self.parent_id,
            role=UserProfile.Role.PARENT,
            status=UserProfile.Status.APPROVED,
        ).exists():
            raise ValidationError({
                'parent': 'Link students only to an approved parent account.'
            })

    def __str__(self):
        return f'{self.parent} - {self.student}'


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

