from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import LoginForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()

            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(60 * 60 * 24 * 30)

            login(request, user)
            messages.success(
                request,
                f'Welcome back, {user.get_full_name() or user.username}!'
            )
            return redirect('dashboard')
        else:
            messages.error(request, 'Incorrect username or password.')

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard_view(request):
    from sections.models import Section
    from students.models import Student
    from attendance.models import AttendanceSession, AttendanceRecord

    today = timezone.localdate()
    month_start = today.replace(day=1)

    # All sections for this teacher
    sections = Section.objects.filter(
        teacher=request.user
    ).order_by('grade_level', 'name')

    total_sections = sections.count()

    # Total active students across all sections
    total_students = Student.objects.filter(
        section__teacher=request.user,
        is_active=True
    ).count()

    # Today's attendance sessions
    todays_sessions = AttendanceSession.objects.filter(
        teacher=request.user,
        date=today
    )

    total_taken_today = todays_sessions.count()

    # Build section cards with at-risk data
    section_data = []
    for section in sections:
        students = Student.objects.filter(section=section, is_active=True)
        student_count = students.count()

        took_attendance_today = todays_sessions.filter(section=section).exists()

        last_session = AttendanceSession.objects.filter(
            section=section
        ).order_by('-date').first()

        # Today's summary for this section
        today_summary = {'present': 0, 'absent': 0, 'late': 0, 'excused': 0, 'total': 0}
        today_session = todays_sessions.filter(section=section).first()
        if today_session:
            today_summary = today_session.get_summary()

        # Sessions this month for this section
        sessions_this_month = AttendanceSession.objects.filter(
            section=section,
            date__gte=month_start,
            date__lte=today
        )
        total_days_this_month = sessions_this_month.count()

        # Per-student attendance rate this month
        at_risk_count = 0
        student_stats = []

        for student in students:
            if total_days_this_month == 0:
                rate = None
            else:
                present_days = AttendanceRecord.objects.filter(
                    session__in=sessions_this_month,
                    student=student,
                    status='P'
                ).count()

                late_days = AttendanceRecord.objects.filter(
                    session__in=sessions_this_month,
                    student=student,
                    status='L'
                ).count()

                # Late counts as 0.5 of a day attended
                attended = present_days + (late_days * 0.5)
                rate = round((attended / total_days_this_month) * 100, 1)

            is_at_risk = rate is not None and rate < 75
            if is_at_risk:
                at_risk_count += 1

            student_stats.append({
                'student': student,
                'rate': rate,
                'is_at_risk': is_at_risk,
            })

        section_data.append({
            'section': section,
            'student_count': student_count,
            'took_attendance_today': took_attendance_today,
            'last_session': last_session,
            'today_summary': today_summary,
            'total_days_this_month': total_days_this_month,
            'at_risk_count': at_risk_count,
            'student_stats': student_stats,
            'month_start': month_start,
        })

    # Recent attendance sessions (last 5)
    recent_sessions = AttendanceSession.objects.filter(
        teacher=request.user
    ).order_by('-date', '-created_at').select_related('section')[:5]

    recent_with_summary = []
    for session in recent_sessions:
        recent_with_summary.append({
            'session': session,
            'summary': session.get_summary(),
        })

    total_at_risk = sum(s['at_risk_count'] for s in section_data)

    context = {
        'today': today,
        'total_sections': total_sections,
        'total_students': total_students,
        'total_taken_today': total_taken_today,
        'section_data': section_data,
        'recent_sessions': recent_with_summary,
        'current_month': today.strftime('%B %Y'),
        'total_at_risk': total_at_risk,
    }
    return render(request, 'dashboard.html', context)

# from django.shortcuts import render, redirect
# from django.contrib.auth import login, logout
# from django.contrib.auth.decorators import login_required
# from django.contrib import messages
# from django.utils import timezone
# from .forms import LoginForm


# def login_view(request):
#     if request.user.is_authenticated:
#         return redirect('dashboard')

#     form = LoginForm(request, data=request.POST or None)

#     if request.method == 'POST':
#         if form.is_valid():
#             user = form.get_user()

#             if not form.cleaned_data.get('remember_me'):
#                 request.session.set_expiry(0)
#             else:
#                 request.session.set_expiry(60 * 60 * 24 * 30)

#             login(request, user)
#             messages.success(
#                 request,
#                 f'Welcome back, {user.get_full_name() or user.username}!'
#             )
#             return redirect('dashboard')
#         else:
#             messages.error(request, 'Incorrect username or password.')

#     return render(request, 'login.html', {'form': form})


# def logout_view(request):
#     logout(request)
#     messages.info(request, 'You have been logged out.')
#     return redirect('login')


# @login_required
# def dashboard_view(request):
#     """
#     Main dashboard — shows real stats about the
#     teacher's sections, students, and attendance.
#     """
#     from sections.models import Section
#     from students.models import Student
#     from attendance.models import AttendanceSession, AttendanceRecord

#     today = timezone.localdate()

#     # ── All sections for this teacher ──
#     sections = Section.objects.filter(
#         teacher=request.user
#     ).order_by('grade_level', 'name')

#     total_sections = sections.count()

#     # ── Total students across all sections ──
#     total_students = Student.objects.filter(
#         section__teacher=request.user,
#         is_active=True
#     ).count()

#     # ── Today's attendance sessions ──
#     todays_sessions = AttendanceSession.objects.filter(
#         teacher=request.user,
#         date=today
#     )

#     total_taken_today  = todays_sessions.count()
#     total_sections_int = total_sections  # for template math

#     # ── Build section cards with student count ──
#     # We add student_count to each section for display
#     section_data = []
#     for section in sections:
#         student_count = Student.objects.filter(
#             section=section,
#             is_active=True
#         ).count()

#         # Did this teacher take attendance for this section today?
#         took_attendance_today = todays_sessions.filter(
#             section=section
#         ).exists()

#         # Last attendance date for this section
#         last_session = AttendanceSession.objects.filter(
#             section=section
#         ).order_by('-date').first()

#         section_data.append({
#             'section':               section,
#             'student_count':         student_count,
#             'took_attendance_today': took_attendance_today,
#             'last_session':          last_session,
#         })

#     # ── Recent attendance sessions (last 5) ──
#     recent_sessions = AttendanceSession.objects.filter(
#         teacher=request.user
#     ).order_by('-date', '-created_at').select_related('section')[:5]

#     recent_with_summary = []
#     for session in recent_sessions:
#         recent_with_summary.append({
#             'session': session,
#             'summary': session.get_summary(),
#         })

#     context = {
#         'today':               today,
#         'total_sections':      total_sections,
#         'total_students':      total_students,
#         'total_taken_today':   total_taken_today,
#         'section_data':        section_data,
#         'recent_sessions':     recent_with_summary,
#     }
#     return render(request, 'dashboard.html', context)