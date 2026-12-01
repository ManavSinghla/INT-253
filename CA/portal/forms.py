from django import forms

from .models import Course, Enrollment


class EnrollmentForm(forms.Form):
    course = forms.ModelChoiceField(queryset=Course.objects.select_related('instructor__user'))

    def __init__(self, *args, student=None, **kwargs):
        self.student = student
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        course = cleaned.get('course')
        if self.student is None:
            raise forms.ValidationError('Student profile required.')
        if course and Enrollment.objects.filter(student=self.student, course=course).exists():
            raise forms.ValidationError(f'Already enrolled in {course.code}.')
        return cleaned
