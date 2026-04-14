from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from sections.models import Section
from .models import Student
from .forms import StudentForm


@login_required
def student_list(request, section_pk):
    """
    Shows all students in a specific section.

    section_pk comes from the URL: /students/section/3/
    We verify the section belongs to the logged-in teacher
    before showing anything.
    """
    # Get the section — but only if it belongs to this teacher
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)

    # Get all students in this section
    students = Student.objects.filter(section=section)

    # Separate active and inactive for display
    active_students = students.filter(is_active=True)
    inactive_students = students.filter(is_active=False)

    context = {
        'section': section,
        'active_students': active_students,
        'inactive_students': inactive_students,
        'total_active': active_students.count(),
        'total_inactive': inactive_students.count(),
        'total': students.count(),
    }
    return render(request, 'student_list.html', context)


@login_required
def student_create(request, section_pk):
    """
    Add a new student to a specific section.

    We pass section_pk in the URL so we know
    which section this student belongs to.
    """
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)

    form = StudentForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            # Don't save yet — we need to attach the section first
            student = form.save(commit=False)
            student.section = section
            student.save()

            messages.success(
                request,
                f'Student "{student.get_full_name()}" added to {section.name}!'
            )
            return redirect('student_list', section_pk=section.pk)

    context = {
        'form': form,
        'section': section,
        'page_title': f'Add Student to {section.name}',
        'btn_label': 'Add Student',
    }
    return render(request, 'student_form.html', context)


@login_required
def student_edit(request, section_pk, student_pk):
    """
    Edit an existing student's information.

    We check BOTH:
    - The section belongs to this teacher
    - The student belongs to that section
    This prevents teachers from editing other teachers' students.
    """
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)
    student = get_object_or_404(Student, pk=student_pk, section=section)

    # instance=student pre-fills the form with existing data
    form = StudentForm(request.POST or None, instance=student)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Student "{student.get_full_name()}" updated successfully!'
            )
            return redirect('student_list', section_pk=section.pk)

    context = {
        'form': form,
        'section': section,
        'student': student,
        'page_title': f'Edit Student — {student.get_full_name()}',
        'btn_label': 'Save Changes',
    }
    return render(request, 'student_form.html', context)


@login_required
def student_delete(request, section_pk, student_pk):
    """
    Delete a student after confirmation.

    GET  → show confirmation page
    POST → actually delete
    """
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)
    student = get_object_or_404(Student, pk=student_pk, section=section)

    if request.method == 'POST':
        name = student.get_full_name()
        student.delete()
        messages.success(request, f'Student "{name}" has been removed.')
        return redirect('student_list', section_pk=section.pk)

    context = {
        'section': section,
        'student': student,
    }
    return render(request, 'student_confirm_delete.html', context)