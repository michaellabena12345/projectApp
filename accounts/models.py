from django.db import models
from django.contrib.auth.models import User


class TeacherProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )
    employee_id = models.CharField(max_length=20, unique=True)
    subject = models.CharField(max_length=100, blank=True)
  
    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"