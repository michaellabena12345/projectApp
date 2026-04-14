from django import forms
from .models import Student


class StudentForm(forms.ModelForm):
    """
    Form for creating and editing a student.

    Notice 'section' is NOT in fields — we set that
    automatically in the view based on which section
    the teacher is currently managing.
    """

    class Meta:
        model = Student
        fields = [
            'student_id',
            'first_name',
            'last_name',
            'gender',
            'date_of_birth',
            'address',
            'is_active',
        ]

        widgets = {
            'student_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2024-0001',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name',
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name',
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select',
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',  # shows a date picker in the browser
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Home address (optional)',
                'rows': 2,
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

        labels = {
            'student_id': 'Student ID',
            'first_name': 'First Name',
            'last_name': 'Last Name',
            'gender': 'Gender',
            'date_of_birth': 'Date of Birth (optional)',
            'address': 'Address (optional)',
            'is_active': 'Currently Enrolled',
        }

    def clean_first_name(self):
        """Capitalize properly: "juan" → "Juan" """
        return self.cleaned_data.get('first_name', '').strip().title()

    def clean_last_name(self):
        return self.cleaned_data.get('last_name', '').strip().title()

    def clean_student_id(self):
        return self.cleaned_data.get('student_id', '').strip().upper()