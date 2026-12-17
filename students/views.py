from django.contrib import messages
from django.db.models import Avg, Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from students.forms import StudentForm
from students.models import Student


@require_http_methods(["GET"])
def student_list(request):
    query = request.GET.get('q', '').strip()
    department = request.GET.get('department', '')
    gender = request.GET.get('gender', '')
    sort_options = {
        'name_asc': 'student_name',
        'name_desc': '-student_name',
        'roll_asc': 'roll_number',
        'roll_desc': '-roll_number',
        'marks_asc': 'marks',
        'marks_desc': '-marks',
        'department_asc': 'department',
        'department_desc': '-department',
    }
    sort_by = request.GET.get('sort', 'name_asc')
    if sort_by not in sort_options:
        sort_by = 'name_asc'

    students = Student.objects.all()

    if query:
        students = students.filter(
            Q(student_name__icontains=query) | Q(roll_number__icontains=query)
        )
    if department:
        students = students.filter(department=department)
    if gender in Student.Gender.values:
        students = students.filter(gender=gender)

    students = students.order_by(sort_options[sort_by])
    filtered_student_count = students.count()
    page_obj = Paginator(students, 10).get_page(request.GET.get('page'))
    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(
        request,
        'student_list.html',
        {
            'students': page_obj,
            'page_obj': page_obj,
            'total_students': Student.objects.count(),
            'department_count': Student.objects.values('department').distinct().count(),
            'average_marks': Student.objects.aggregate(average=Avg('marks'))['average'] or 0,
            'filtered_student_count': filtered_student_count,
            'query_string': query_params.urlencode(),
            'departments': Student.objects.order_by('department')
            .values_list('department', flat=True)
            .distinct(),
            'gender_choices': Student.Gender.choices,
            'query': query,
            'selected_department': department,
            'selected_gender': gender,
            'sort_by': sort_by,
        },
    )


@require_http_methods(["GET", "POST"])
def add_student(request):
    form = StudentForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')

    return render(
        request,
        'add_student.html',
        {'form': form, 'title': 'Add Student'},
    )


@require_http_methods(["GET", "POST"])
def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    form = StudentForm(request.POST or None, instance=student)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')

    return render(
        request,
        'edit_student.html',
        {'form': form, 'title': 'Edit Student', 'student': student},
    )


@require_http_methods(["GET", "POST"])
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('student_list')

    return render(
        request,
        'students/student_confirm_delete.html',
        {'student': student},
    )
