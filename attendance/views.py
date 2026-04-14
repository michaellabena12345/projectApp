import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from sections.models import Section
from students.models import Student
from .models import AttendanceSession, AttendanceRecord
from .forms import AttendanceSessionForm


@login_required
def attendance_select(request):
    """
    STEP 1 of taking attendance.

    Shows a form where the teacher picks:
      - Which section
      - Which date

    GET  → show the selection form
    POST → validate selection, then redirect to the marking page
    """

    # Pass request.user to the form so it can filter sections
    form = AttendanceSessionForm(
        teacher=request.user,
        data=request.POST or None
    )

    if request.method == 'POST':
        if form.is_valid():
            section = form.cleaned_data['section']
            date    = form.cleaned_data['date']

            # Check if this section has any active students
            student_count = Student.objects.filter(
                section=section,
                is_active=True
            ).count()

            if student_count == 0:
                messages.warning(
                    request,
                    f'"{section.name}" has no active students yet. '
                    f'Add students to this section first.'
                )
                return redirect('attendance_select')

            # Redirect to the marking page
            # We pass section ID and date as URL parameters
            return redirect(
                'attendance_mark',
                section_pk=section.pk,
                date_str=str(date)   # converts date to "2025-01-15"
            )

    # Get teacher's sections for the sidebar hint
    teacher_sections = Section.objects.filter(teacher=request.user)

    context = {
        'form': form,
        'teacher_sections': teacher_sections,
        'today': timezone.localdate(),
    }
    return render(request, 'attendance_select.html', context)


@login_required
def attendance_mark(request, section_pk, date_str):
    """
    STEP 2 of taking attendance.

    Shows a list of ALL active students in the section
    with radio buttons to mark each one as P/A/L/E.

    GET  → load the marking page
           If attendance was already taken for this date,
           pre-fill with existing records.

    POST → save all attendance records
    """
    from datetime import date as date_type

    # Security: make sure this section belongs to the logged-in teacher
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)

    # Convert the date string from the URL back to a date object
    # date_str format: "2025-01-15"
    try:
        attendance_date = date_type.fromisoformat(date_str)
    except ValueError:
        messages.error(request, 'Invalid date format.')
        return redirect('attendance_select')

    # Get all active students in this section, sorted by last name
    students = Student.objects.filter(
        section=section,
        is_active=True
    ).order_by('last_name', 'first_name')

    if not students.exists():
        messages.warning(request, 'No active students in this section.')
        return redirect('attendance_select')

    # Check if a session already exists for this section + date
    # get_or_create returns (object, created)
    # created = True if new, False if it already existed
    session, created = AttendanceSession.objects.get_or_create(
        section=section,
        date=attendance_date,
        defaults={'teacher': request.user}
    )

    # Build existing records lookup dict for pre-filling the form
    # Format: {student_id: AttendanceRecord}
    # This lets us quickly check if a student already has a record
    existing_records = {}
    for record in session.records.all():
        existing_records[record.student_id] = record

    if request.method == 'POST':
        # Process each student's submitted attendance
        errors = []

        for student in students:
            # The form field name for each student is "status_<student_id>"
            # Example: "status_42" for student with pk=42
            status_key  = f'status_{student.pk}'
            remarks_key = f'remarks_{student.pk}'

            status  = request.POST.get(status_key)
            remarks = request.POST.get(remarks_key, '').strip()

            # Validate status value
            valid_statuses = ['P', 'A', 'L', 'E']
            if status not in valid_statuses:
                errors.append(f'Invalid status for {student.get_full_name()}')
                continue

            # update_or_create:
            # - If record exists for this session+student → UPDATE it
            # - If it doesn't exist → CREATE it
            # This handles both fresh attendance AND editing existing attendance
            AttendanceRecord.objects.update_or_create(
                session=session,
                student=student,
                defaults={
                    'status':  status,
                    'remarks': remarks,
                }
            )

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            summary = session.get_summary()
            messages.success(
                request,
                f'Attendance saved! '
                f'Present: {summary["present"]}, '
                f'Absent: {summary["absent"]}, '
                f'Late: {summary["late"]}, '
                f'Excused: {summary["excused"]}'
            )
            return redirect(
                'attendance_detail',
                session_pk=session.pk
            )

    # Build student data list with their current status for the template
    # Each item has the student + their current record (if any)
    student_data = []
    for student in students:
        record = existing_records.get(student.pk)
        student_data.append({
            'student': student,
            'current_status': record.status if record else 'P',
            'current_remarks': record.remarks if record else '',
        })

    context = {
        'section': section,
        'attendance_date': attendance_date,
        'student_data': student_data,
        'session': session,
        'is_new': created,
        'status_choices': AttendanceRecord.STATUS_CHOICES,
    }
    return render(request, 'attendance_mark.html', context)


@login_required
def attendance_detail(request, session_pk):
    """
    Shows a read-only summary of a completed attendance session.
    Displays all students and their statuses in a clean table.
    Also shows summary counts (present/absent/late/excused).
    """
    session = get_object_or_404(
        AttendanceSession,
        pk=session_pk,
        teacher=request.user
    )

    records = session.records.select_related('student').order_by(
        'student__last_name',
        'student__first_name'
    )

    summary = session.get_summary()

    context = {
        'session': session,
        'records': records,
        'summary': summary,
    }
    return render(request, 'attendance_detail.html', context)


@login_required
def attendance_history(request, section_pk):
    """
    Shows a list of all past attendance sessions for a section.
    Teacher can see every date attendance was taken,
    click on any date to view the full record.
    """
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)

    sessions = AttendanceSession.objects.filter(
        section=section
    ).order_by('-date')  # newest first

    # Add summary to each session for display in the list
    sessions_with_summary = []
    for session in sessions:
        sessions_with_summary.append({
            'session': session,
            'summary': session.get_summary(),
        })

    context = {
        'section': section,
        'sessions_with_summary': sessions_with_summary,
        'total_sessions': sessions.count(),
    }
    return render(request, 'attendance_history.html', context)