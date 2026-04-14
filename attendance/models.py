from django.db import models
from django.contrib.auth.models import User
from sections.models import Section
from students.models import Student


class AttendanceSession(models.Model):
    """
    Represents ONE attendance taking session.
    Example: "Grade 7 Einstein — January 15, 2025"

    Think of this as the "header" of an attendance sheet.
    One session covers one section on one date.
    The actual per-student records are in AttendanceRecord below.

    Why do we have a separate session model?
    Because we need to know:
      - Was attendance taken today or not?
      - Who took it and when?
    Without this model, we'd have no way to tell if a teacher
    forgot to take attendance vs. everyone just happened to be absent.
    """

    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='attendance_sessions'
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='attendance_sessions'
    )

    date = models.DateField()

    # When this session record was created and last modified
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date']
        # One session per section per date — no duplicates
        unique_together = ['section', 'date']

    def __str__(self):
        return f"{self.section} — {self.date}"

    def get_summary(self):
        """
        Returns a dictionary counting each status.
        Example: {'P': 25, 'A': 2, 'L': 1, 'E': 0}
        We'll use this in templates to show the summary.
        """
        records = self.records.all()
        return {
            'present': records.filter(status='P').count(),
            'absent':  records.filter(status='A').count(),
            'late':    records.filter(status='L').count(),
            'excused': records.filter(status='E').count(),
            'total':   records.count(),
        }


class AttendanceRecord(models.Model):
    """
    One row = one student's attendance for one session.

    Example:
      Session: Grade 7 Einstein — Jan 15
      Student: Juan Dela Cruz
      Status:  Present
      Remarks: (empty)

    STATUS CHOICES:
      P = Present  (student is in class)
      A = Absent   (student did not come)
      L = Late     (student arrived late)
      E = Excused  (student is absent but with valid reason)
    """

    STATUS_CHOICES = [
        ('P', 'Present'),
        ('A', 'Absent'),
        ('L', 'Late'),
        ('E', 'Excused'),
    ]

    # Which session this record belongs to
    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='records'
        # related_name lets us do: session.records.all()
    )

    # Which student this record is for
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    status = models.CharField(
        max_length=1,
        choices=STATUS_CHOICES,
        default='P'  # Default to Present
    )

    # Optional notes (e.g., "Called in sick", "Doctor's appointment")
    remarks = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['student__last_name', 'student__first_name']
        # One record per student per session
        unique_together = ['session', 'student']

    def __str__(self):
        return f"{self.student} — {self.get_status_display()} ({self.session.date})"