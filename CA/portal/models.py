from django.conf import settings
from django.db import models


class Instructor(models.Model):
    """Instructor profile linked 1-to-1 with a Django User."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='instructor_profile',
    )
    department = models.CharField(max_length=100)
    bio = models.TextField(blank=True)

    def __str__(self) -> str:
        name = self.user.get_full_name() or self.user.username
        return f'{name} ({self.department})'


class Student(models.Model):
    """Student profile linked 1-to-1 with a Django User."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    roll_number = models.CharField(max_length=30, unique=True)
    program = models.CharField(max_length=100, default='B.Tech CSE')

    def __str__(self) -> str:
        name = self.user.get_full_name() or self.user.username
        return f'{name} [{self.roll_number}]'


class Course(models.Model):
    """Course taught by an Instructor."""

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey(
        Instructor,
        on_delete=models.CASCADE,
        related_name='courses',
    )
    credits = models.PositiveSmallIntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['code']

    def __str__(self) -> str:
        return f'{self.code}: {self.title}'


class Enrollment(models.Model):
    """Enrollment linking a Student to a Course, enforcing uniqueness."""

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-enrolled_at']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'course'],
                name='unique_student_course_enrollment',
            )
        ]

    def __str__(self) -> str:
        return f'{self.student.roll_number} -> {self.course.code}'
