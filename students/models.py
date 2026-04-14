from django.db import models
from sections.models import Section


class Student(models.Model):
    """
    Represents a student enrolled in a section.

    Each student belongs to ONE section.
    One section can have MANY students.
    This is a ForeignKey relationship.

    Fields:
      section       → which section this student belongs to
      first_name    → student's first name
      last_name     → student's last name
      student_id    → school-issued ID number
      gender        → Male / Female
      date_of_birth → optional
      address       → optional
      is_active     → True = enrolled, False = dropped/transferred
      created_at    → when this record was created
    """

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE,
        related_name='students'
        # ForeignKey = one section has MANY students
        # CASCADE = if section is deleted, delete its students too
        # related_name = lets us do section.students.all() later
    )

    student_id = models.CharField(
        max_length=20,
        unique=True,
        help_text='School-issued student ID number'
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(
        default=True,
        help_text='Uncheck if student has dropped or transferred'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Default sort: last name then first name (alphabetical)
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name}, {self.first_name} ({self.student_id})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"