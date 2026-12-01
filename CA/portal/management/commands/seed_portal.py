from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from portal.models import Course, Enrollment, Instructor, Student

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed sample Admin, Instructor, Student, Course, and Enrollment records.'

    def handle(self, *args, **options):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@portal.edu', 'admin1234')

        inst1_user, _ = User.objects.get_or_create(
            username='prof_sharma',
            defaults={
                'first_name': 'Ananya',
                'last_name': 'Sharma',
                'email': 'ananya.sharma@portal.edu',
            },
        )
        inst1_user.set_password('instructor123')
        inst1_user.save()
        inst1, _ = Instructor.objects.get_or_create(
            user=inst1_user,
            defaults={'department': 'Computer Science', 'bio': 'Web & Distributed Systems'},
        )

        inst2_user, _ = User.objects.get_or_create(
            username='prof_verma',
            defaults={
                'first_name': 'Rohan',
                'last_name': 'Verma',
                'email': 'rohan.verma@portal.edu',
            },
        )
        inst2_user.set_password('instructor123')
        inst2_user.save()
        inst2, _ = Instructor.objects.get_or_create(
            user=inst2_user,
            defaults={'department': 'Data Science', 'bio': 'Databases & Machine Learning'},
        )

        stu1_user, _ = User.objects.get_or_create(
            username='student_aarav',
            defaults={
                'first_name': 'Aarav',
                'last_name': 'Patel',
                'email': 'aarav@portal.edu',
            },
        )
        stu1_user.set_password('student123')
        stu1_user.save()
        stu1, _ = Student.objects.get_or_create(
            user=stu1_user,
            defaults={'roll_number': '12201001', 'program': 'B.Tech CSE'},
        )

        stu2_user, _ = User.objects.get_or_create(
            username='student_meera',
            defaults={
                'first_name': 'Meera',
                'last_name': 'Nair',
                'email': 'meera@portal.edu',
            },
        )
        stu2_user.set_password('student123')
        stu2_user.save()
        stu2, _ = Student.objects.get_or_create(
            user=stu2_user,
            defaults={'roll_number': '12201002', 'program': 'B.Tech CSE'},
        )

        courses_data = [
            ('INT253', 'Full-Stack Web Development with Django', inst1, 4,
             'Models, ORM queries, forms, sessions, authentication, and CSRF security.'),
            ('CSE310', 'Database Management Systems', inst2, 3,
             'Relational modeling, indexing, transactions, and SQL optimization.'),
            ('CSE402', 'Cloud Native Microservices', inst1, 3,
             'Containers, REST APIs, and scalable distributed architectures.'),
            ('INT344', 'Applied Machine Learning', inst2, 4,
             'Supervised learning, model evaluation, and feature engineering.'),
        ]
        created_courses = {}
        for code, title, instructor, credits, desc in courses_data:
            course, _ = Course.objects.get_or_create(
                code=code,
                defaults={
                    'title': title,
                    'instructor': instructor,
                    'credits': credits,
                    'description': desc,
                },
            )
            created_courses[code] = course

        Enrollment.objects.get_or_create(student=stu1, course=created_courses['INT253'])
        Enrollment.objects.get_or_create(student=stu2, course=created_courses['INT253'])
        Enrollment.objects.get_or_create(student=stu2, course=created_courses['CSE310'])

        self.stdout.write(self.style.SUCCESS('Seeded portal demo accounts and courses.'))
