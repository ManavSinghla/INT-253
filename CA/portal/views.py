from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EnrollmentForm
from .models import Course, Enrollment


def _role(user):
    if hasattr(user, 'student_profile'):
        return 'student'
    if hasattr(user, 'instructor_profile'):
        return 'instructor'
    return None


def role_required(expected):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if _role(request.user) != expected:
                return HttpResponseForbidden(f'{expected.title()} role required.')
            return view(request, *args, **kwargs)
        return wrapped
    return decorator


def course_list(request):
    q = request.GET.get('q', '').strip()
    courses = Course.objects.select_related('instructor__user').annotate(enrolled_count=Count('enrollments'))
    if q:
        courses = courses.filter(Q(code__icontains=q) | Q(title__icontains=q) | Q(instructor__user__username__icontains=q))

    role = _role(request.user) if request.user.is_authenticated else None
    enrolled_ids = set(Enrollment.objects.filter(student=request.user.student_profile).values_list('course_id', flat=True)) if role == 'student' else set()
    selected_ids = request.session.get('selected_courses', [])

    return render(request, 'portal/course_list.html', {
        'courses': courses,
        'q': q,
        'role': role,
        'enrolled_ids': enrolled_ids,
        'selected_ids': set(selected_ids),
        'selected_courses': Course.objects.filter(id__in=selected_ids),
    })


@login_required
def dashboard(request):
    role = _role(request.user)
    if role == 'student':
        return redirect('student_dashboard')
    if role == 'instructor':
        return redirect('instructor_dashboard')
    return HttpResponseForbidden('No Student or Instructor profile assigned.')


@role_required('student')
def student_dashboard(request):
    student = request.user.student_profile
    selected_ids = request.session.get('selected_courses', [])
    return render(request, 'portal/student_dashboard.html', {
        'student': student,
        'enrollments': Enrollment.objects.filter(student=student).select_related('course__instructor__user'),
        'available_courses': Course.objects.exclude(enrollments__student=student).select_related('instructor__user'),
        'selected_courses': Course.objects.filter(id__in=selected_ids),
        'form': EnrollmentForm(student=student),
    })


@role_required('instructor')
def instructor_dashboard(request):
    instructor = request.user.instructor_profile
    courses = (
        Course.objects.filter(instructor=instructor)
        .annotate(enrolled_count=Count('enrollments'))
        .prefetch_related('enrollments__student__user')
    )
    return render(request, 'portal/instructor_dashboard.html', {
        'instructor': instructor,
        'courses': courses,
    })


@role_required('student')
@require_POST
def enroll_course(request):
    student = request.user.student_profile
    form = EnrollmentForm(request.POST, student=student)
    if form.is_valid():
        course = form.cleaned_data['course']
        Enrollment.objects.create(student=student, course=course)
        selected = request.session.get('selected_courses', [])
        if course.id in selected:
            selected.remove(course.id)
            request.session['selected_courses'] = selected
        messages.success(request, f'Enrolled in {course.code}.')
    else:
        for err in form.non_field_errors():
            messages.error(request, err)
    return redirect(request.POST.get('next') or 'student_dashboard')


@role_required('student')
@require_POST
def withdraw_course(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=request.user.student_profile)
    code = enrollment.course.code
    enrollment.delete()
    messages.info(request, f'Withdrawn from {code}.')
    return redirect('student_dashboard')


@role_required('student')
@require_POST
def toggle_select_course(request, course_id):
    get_object_or_404(Course, id=course_id)
    selected = list(request.session.get('selected_courses', []))
    if course_id in selected:
        selected.remove(course_id)
    else:
        selected.append(course_id)
    request.session['selected_courses'] = selected
    return redirect(request.POST.get('next') or 'course_list')


@role_required('student')
@require_POST
def enroll_selected_courses(request):
    student = request.user.student_profile
    selected = request.session.get('selected_courses', [])
    for course in Course.objects.filter(id__in=selected):
        form = EnrollmentForm({'course': course.id}, student=student)
        if form.is_valid():
            Enrollment.objects.create(student=student, course=course)
    request.session['selected_courses'] = []
    messages.success(request, 'Processed selected courses.')
    return redirect('student_dashboard')
