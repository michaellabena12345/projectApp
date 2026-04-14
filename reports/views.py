from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from sections.models import Section
from students.models import Student
from attendance.models import AttendanceSession, AttendanceRecord
from .forms import ReportFilterForm


@login_required
def report_select(request):
    """
    STEP 1: Teacher selects which section and month
    to generate a report for.

    GET  → show the selection form
    POST → validate and redirect to the report page
    """
    form = ReportFilterForm(
        teacher=request.user,
        data=request.POST or None
    )

    if request.method == 'POST':
        if form.is_valid():
            section_id = form.cleaned_data['section'].pk
            month_str  = form.cleaned_data['month']  # "2025-01"
            return redirect(
                'report_monthly',
                section_pk=section_id,
                month_str=month_str
            )

    teacher_sections = Section.objects.filter(teacher=request.user)

    context = {
        'form': form,
        'teacher_sections': teacher_sections,
    }
    return render(request, 'report_select.html', context)


@login_required
def report_monthly(request, section_pk, month_str):
    """
    STEP 2: The actual report page.

    Shows a table like this:

    Student Name  | 1 | 2 | 3 | ... | 31 | P  | A | L | E | Rate
    Juan Dela Cruz| P | P | A | ... | P  | 20 | 2 | 1 | 0 | 87%
    Maria Santos  | P | L | P | ... | E  | 18 | 1 | 2 | 1 | 90%

    Each column is a day of the month.
    Each cell shows P/A/L/E or '-' if no class that day.

    How we build this:
    1. Parse month_str into year + month integers
    2. Get all attendance sessions for this section in that month
    3. Get all active students in this section
    4. For each student, look up their record for each session date
    5. Count totals and calculate attendance rate
    """
    from datetime import date
    import calendar

    # Security check
    section = get_object_or_404(Section, pk=section_pk, teacher=request.user)

    # Parse "2025-01" → year=2025, month=1
    try:
        parts   = month_str.split('-')
        year    = int(parts[0])
        month   = int(parts[1])
    except (ValueError, IndexError, AttributeError):
        messages.error(request, 'Invalid month format.')
        return redirect('report_select')

    # Get a date object for the first day of this month
    # We use this for display (month name, year)
    first_day = date(year, month, 1)

    # Get the last day of the month
    # calendar.monthrange returns (weekday_of_first_day, number_of_days)
    _, last_day_num = calendar.monthrange(year, month)

    # ── STEP A: Get all sessions for this section in this month ──
    # These are the actual days attendance was taken.
    # We order by date so the columns appear in chronological order.
    sessions = AttendanceSession.objects.filter(
        section=section,
        date__year=year,
        date__month=month
    ).order_by('date')

    # If no sessions found at all for this month
    if not sessions.exists():
        context = {
            'section': section,
            'month_str': month_str,
            'first_day': first_day,
            'no_data': True,
        }
        return render(request, 'report_monthly.html', context)

    # ── STEP B: Get all active students ──
    students = Student.objects.filter(
        section=section,
        is_active=True
    ).order_by('last_name', 'first_name')

    # ── STEP C: Build a lookup dictionary ──
    # Format: { (student_id, session_id): AttendanceRecord }
    # This lets us quickly find any student's record for any date
    # without hitting the database inside the loop.
    #
    # select_related('student', 'session') = fetch related objects
    # in ONE query instead of N queries (more efficient)
    all_records = AttendanceRecord.objects.filter(
        session__in=sessions
    ).select_related('student', 'session')

    # Build the lookup dict
    record_lookup = {}
    for record in all_records:
        key = (record.student_id, record.session_id)
        record_lookup[key] = record

    # ── STEP D: Build the report data structure ──
    # For each student, we create:
    # {
    #   'student': <Student>,
    #   'daily': [  ← one entry per session date
    #     {'date': date, 'status': 'P', 'symbol': 'P'},
    #     {'date': date, 'status': 'A', 'symbol': 'A'},
    #     ...
    #   ],
    #   'totals': {'P': 20, 'A': 2, 'L': 1, 'E': 0},
    #   'rate': 87.5,
    #   'rate_class': 'good'   ← for color coding
    # }
    report_data = []

    for student in students:
        daily    = []
        totals   = {'P': 0, 'A': 0, 'L': 0, 'E': 0}

        for session in sessions:
            key    = (student.pk, session.pk)
            record = record_lookup.get(key)

            if record:
                status = record.status
                totals[status] += 1
            else:
                # Student has no record for this date
                # (maybe they were added after attendance was taken)
                status = None

            daily.append({
                'session': session,
                'date':    session.date,
                'status':  status,
            })

        # ── Calculate attendance rate ──
        # Rate = (Present + Late) / Total sessions taken
        # We count Late as "attended" since they still came to class.
        # Excused is not counted against the student.
        total_sessions = len(sessions)
        attended       = totals['P'] + totals['L']

        if total_sessions > 0:
            rate = round((attended / total_sessions) * 100, 1)
        else:
            rate = 0

        # Color code the rate
        if rate >= 90:
            rate_class = 'excellent'   # green
        elif rate >= 75:
            rate_class = 'good'        # blue
        elif rate >= 60:
            rate_class = 'warning'     # yellow
        else:
            rate_class = 'danger'      # red

        report_data.append({
            'student':    student,
            'daily':      daily,
            'totals':     totals,
            'rate':       rate,
            'rate_class': rate_class,
        })

    # ── STEP E: Overall class summary ──
    # Count totals across ALL students for the summary cards
    overall = {'P': 0, 'A': 0, 'L': 0, 'E': 0}
    for row in report_data:
        for status in ['P', 'A', 'L', 'E']:
            overall[status] += row['totals'][status]

    # Average attendance rate across all students
    if report_data:
        avg_rate = round(
            sum(row['rate'] for row in report_data) / len(report_data),
            1
        )
    else:
        avg_rate = 0

    context = {
        'section':     section,
        'month_str':   month_str,
        'first_day':   first_day,
        'sessions':    sessions,
        'report_data': report_data,
        'overall':     overall,
        'avg_rate':    avg_rate,
        'no_data':     False,
        'total_students': students.count(),
        'total_sessions': sessions.count(),
    }
    return render(request, 'report_monthly.html', context)