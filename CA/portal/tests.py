from django.contrib import admin
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.test import Client, TestCase
from django.urls import reverse

from .forms import EnrollmentForm
from .models import Course, Enrollment, Instructor, Student

User = get_user_model()


class PortalTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser('admin_t', 'a@t.edu', 'pass12345')
        self.inst_user = User.objects.create_user('inst1', password='pass12345')
        self.instructor = Instructor.objects.create(user=self.inst_user, department='CS')
        self.stu_user = User.objects.create_user('stu1', password='pass12345')
        self.student = Student.objects.create(user=self.stu_user, roll_number='12201001')
        self.course1 = Course.objects.create(code='INT253', title='Django', instructor=self.instructor)
        self.course2 = Course.objects.create(code='CSE310', title='DBMS', instructor=self.instructor)

    def test_models_unique_and_form_duplicate_prevention(self):
        form = EnrollmentForm({'course': self.course1.id}, student=self.student)
        self.assertTrue(form.is_valid())
        Enrollment.objects.create(student=self.student, course=self.course1)

        with self.assertRaises(IntegrityError), transaction.atomic():
            Enrollment.objects.create(student=self.student, course=self.course1)

        dup_form = EnrollmentForm({'course': self.course1.id}, student=self.student)
        self.assertFalse(dup_form.is_valid())

    def test_orm_queries_and_admin(self):
        Enrollment.objects.create(student=self.student, course=self.course1)
        self.assertEqual(Course.objects.annotate(c=Count('enrollments')).get(id=self.course1.id).c, 1)
        resp = self.client.get(reverse('course_list'), {'q': 'Django'})
        self.assertContains(resp, 'INT253')
        self.assertNotContains(resp, 'CSE310')

        for model in (Student, Instructor, Course, Enrollment):
            self.assertIn(model, admin.site._registry)

    def test_roles_and_protected_dashboards(self):
        self.assertRedirects(self.client.get(reverse('student_dashboard')), f"{reverse('login')}?next={reverse('student_dashboard')}")

        self.client.force_login(self.stu_user)
        self.assertEqual(self.client.get(reverse('student_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('instructor_dashboard')).status_code, 403)

        self.client.force_login(self.inst_user)
        self.assertEqual(self.client.get(reverse('instructor_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('student_dashboard')).status_code, 403)

    def test_sessions_and_csrf_enroll_withdraw_logout(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.stu_user)

        # CSRF required on enroll
        self.assertEqual(csrf_client.post(reverse('enroll_course'), {'course': self.course1.id}).status_code, 403)

        token = csrf_client.get(reverse('student_dashboard')).cookies['csrftoken'].value

        # Session select toggle + bulk enroll
        csrf_client.post(reverse('toggle_select_course', args=[self.course1.id]), {'csrfmiddlewaretoken': token})
        self.assertEqual(csrf_client.session['selected_courses'], [self.course1.id])
        csrf_client.post(reverse('enroll_selected_courses'), {'csrfmiddlewaretoken': token})
        enrollment = Enrollment.objects.get(student=self.student, course=self.course1)

        # Duplicate enroll via POST does not create second row
        csrf_client.post(reverse('enroll_course'), {'course': self.course1.id, 'csrfmiddlewaretoken': token})
        self.assertEqual(Enrollment.objects.filter(student=self.student, course=self.course1).count(), 1)

        # CSRF required on withdraw
        self.assertEqual(csrf_client.post(reverse('withdraw_course', args=[enrollment.id])).status_code, 403)
        csrf_client.post(reverse('withdraw_course', args=[enrollment.id]), {'csrfmiddlewaretoken': token})
        self.assertFalse(Enrollment.objects.filter(id=enrollment.id).exists())

        # Logout via POST
        self.assertRedirects(csrf_client.post(reverse('logout'), {'csrfmiddlewaretoken': token}), reverse('login'))
