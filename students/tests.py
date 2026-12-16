from datetime import date, time
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Attendance, Schedule, Student


class StudentManagementTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username='student-admin',
            password='test-password-123',
        )
        self.client.force_login(self.user)
        self.student_data = {
            'name': 'Asha Rao',
            'roll_number': 'STU-001',
            'email': 'asha@example.com',
            'age': 20,
            'department': 'Computer Science',
            'phone': '1234567890',
            'address': 'Hyderabad',
        }

    def create_attendance_context(self):
        student = Student.objects.create(**self.student_data)
        attendance_date = date(2026, 12, 16)
        attendance_data = {
            'student': student.pk,
            'date': attendance_date.isoformat(),
            'status': Attendance.Status.PRESENT,
            'notes': 'On time',
        }
        return student, attendance_date, attendance_data

    def create_schedule_context(self):
        student = Student.objects.create(**self.student_data)
        schedule_data = {
            'student': student.pk,
            'weekday': Schedule.Weekday.MONDAY,
            'subject': 'Mathematics',
            'start_time': '09:00',
            'end_time': '10:00',
            'teacher': 'Ms Rao',
            'room': 'A101',
        }
        return student, schedule_data

    def test_login_page_uses_student_app_template(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/login.html')
        self.assertContains(response, 'studenthub-help-panel')

    def test_logged_out_homepage_shows_public_landing_page(self):
        self.client.logout()

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'students/landing.html')
        self.assertContains(response, reverse('login'))
        self.assertContains(response, 'studenthub-help-panel')

    def test_successful_login_redirects_to_dashboard(self):
        self.client.logout()

        response = self.client.post(
            reverse('login'),
            {'username': 'student-admin', 'password': 'test-password-123'},
        )

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_dashboard_shows_database_counts(self):
        student = Student.objects.create(**self.student_data)
        Attendance.objects.create(
            student=student,
            date=date(2026, 12, 16),
            status=Attendance.Status.PRESENT,
        )
        Schedule.objects.create(
            student=student,
            weekday=Schedule.Weekday.MONDAY,
            subject='Mathematics',
            start_time=time(9),
            end_time=time(10),
        )

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 1)
        self.assertEqual(response.context['total_attendance'], 1)
        self.assertEqual(response.context['total_schedules'], 1)
        self.assertContains(response, 'studenthub-help-panel')

    def test_add_student_saves_record(self):
        response = self.client.post(reverse('add_student'), self.student_data)

        self.assertRedirects(response, reverse('student_list'))
        self.assertEqual(Student.objects.count(), 1)

    def test_student_list_shows_saved_record(self):
        Student.objects.create(**self.student_data)

        response = self.client.get(reverse('student_list'))

        self.assertContains(response, 'Asha Rao')
        self.assertTemplateUsed(response, 'students/student_list.html')

    def test_delete_student_requires_confirmation_then_removes_record(self):
        student = Student.objects.create(**self.student_data)
        delete_url = reverse('delete_student', args=[student.pk])

        confirm_response = self.client.get(delete_url)
        self.assertContains(confirm_response, 'Asha Rao')

        response = self.client.post(delete_url)

        self.assertRedirects(response, reverse('student_list'))
        self.assertFalse(Student.objects.exists())

    def test_create_attendance_record(self):
        _, _, attendance_data = self.create_attendance_context()

        response = self.client.post(
            reverse('add_attendance'),
            attendance_data,
        )

        self.assertRedirects(response, reverse('attendance_list'))
        self.assertEqual(Attendance.objects.count(), 1)

    def test_duplicate_student_attendance_on_same_date_is_rejected(self):
        student, attendance_date, attendance_data = self.create_attendance_context()
        Attendance.objects.create(
            student=student,
            date=attendance_date,
            status=Attendance.Status.PRESENT,
        )

        response = self.client.post(
            reverse('add_attendance'),
            {**attendance_data, 'status': Attendance.Status.LATE},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(Attendance.objects.count(), 1)

    def test_attendance_can_be_updated_and_deleted(self):
        student, attendance_date, attendance_data = self.create_attendance_context()
        attendance = Attendance.objects.create(
            student=student,
            date=attendance_date,
            status=Attendance.Status.PRESENT,
        )
        update_response = self.client.post(
            reverse('update_attendance', args=[attendance.pk]),
            {**attendance_data, 'status': Attendance.Status.LATE},
        )

        self.assertRedirects(update_response, reverse('attendance_list'))
        attendance.refresh_from_db()
        self.assertEqual(attendance.status, Attendance.Status.LATE)

        delete_response = self.client.post(
            reverse('delete_attendance', args=[attendance.pk]),
        )

        self.assertRedirects(delete_response, reverse('attendance_list'))
        self.assertFalse(Attendance.objects.exists())

    def test_attendance_page_lists_student_and_status(self):
        student, attendance_date, _ = self.create_attendance_context()
        Attendance.objects.create(
            student=student,
            date=attendance_date,
            status=Attendance.Status.PRESENT,
        )

        response = self.client.get(reverse('attendance_list'))

        self.assertContains(response, student.name)
        self.assertContains(response, 'Present')
        self.assertTemplateUsed(response, 'students/attendance_list.html')

    def test_create_schedule_record(self):
        _, schedule_data = self.create_schedule_context()

        response = self.client.post(reverse('add_schedule'), schedule_data)

        self.assertRedirects(response, reverse('schedule_list'))
        self.assertEqual(Schedule.objects.count(), 1)

    def test_overlapping_schedule_is_rejected(self):
        student, schedule_data = self.create_schedule_context()
        Schedule.objects.create(
            student=student,
            weekday=Schedule.Weekday.MONDAY,
            subject='Mathematics',
            start_time=time(9),
            end_time=time(10),
        )

        response = self.client.post(
            reverse('add_schedule'),
            {
                **schedule_data,
                'subject': 'Science',
                'start_time': '09:30',
                'end_time': '10:30',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(Schedule.objects.count(), 1)

    def test_schedule_can_be_updated_and_deleted(self):
        student, schedule_data = self.create_schedule_context()
        schedule = Schedule.objects.create(
            student=student,
            weekday=Schedule.Weekday.MONDAY,
            subject='Mathematics',
            start_time=time(9),
            end_time=time(10),
        )
        update_data = {**schedule_data, 'subject': 'Advanced Mathematics'}

        update_response = self.client.post(
            reverse('update_schedule', args=[schedule.pk]),
            update_data,
        )

        self.assertRedirects(update_response, reverse('schedule_list'))
        schedule.refresh_from_db()
        self.assertEqual(schedule.subject, 'Advanced Mathematics')

        delete_response = self.client.post(
            reverse('delete_schedule', args=[schedule.pk]),
        )

        self.assertRedirects(delete_response, reverse('schedule_list'))
        self.assertFalse(Schedule.objects.exists())

    def test_schedule_page_lists_student_and_subject(self):
        student, _ = self.create_schedule_context()
        Schedule.objects.create(
            student=student,
            weekday=Schedule.Weekday.MONDAY,
            subject='Mathematics',
            start_time=time(9),
            end_time=time(10),
        )

        response = self.client.get(reverse('schedule_list'))

        self.assertContains(response, student.name)
        self.assertContains(response, 'Mathematics')
        self.assertTemplateUsed(response, 'students/schedule_list.html')
