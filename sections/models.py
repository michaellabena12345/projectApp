from django.db import models
from django.contrib.auth.models import User


class Section(models.Model):
    """
    Represents a class section.
    
    Each section belongs to ONE teacher (the one who created it).
    Examples: "Grade 7 - Einstein", "Grade 10 - Rizal"
    
    Fields:
      teacher       → which teacher owns this section
      name          → section name (e.g. "Einstein")
      grade_level   → e.g. "Grade 7"
      school_year   → e.g. "2024-2025"
      description   → optional notes about the section
      created_at    → automatically recorded when section is created
    """

    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sections'
        # ForeignKey = one teacher can have MANY sections
        # on_delete=CASCADE = if teacher is deleted, delete their sections too
        # related_name = lets us do teacher.sections.all() later
    )

    name = models.CharField(max_length=100)
    grade_level = models.CharField(max_length=50)
    school_year = models.CharField(max_length=20)
    description = models.TextField(blank=True)  # optional

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['grade_level', 'name']  # default sort order
        # Prevent duplicate section names per teacher per school year
        unique_together = ['teacher', 'name', 'school_year']

    def __str__(self):
        return f"{self.grade_level} - {self.name} ({self.school_year})"