from django import forms
from .models import Section


class SectionForm(forms.ModelForm):
    """
    ModelForm automatically creates form fields
    based on the Section model we defined.
    
    We just specify which fields to show
    and customize their appearance.
    """

    class Meta:
        model = Section
        # 'teacher' is NOT included here because we set it
        # automatically in the view (current logged-in teacher)
        fields = ['grade_level', 'name', 'school_year', 'description']

        widgets = {
            'grade_level': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Grade 7',
            }),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Einstein',
            }),
            'school_year': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2024-2025',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Optional notes about this section...',
                'rows': 3,
            }),
        }

        labels = {
            'grade_level': 'Grade Level',
            'name': 'Section Name',
            'school_year': 'School Year',
            'description': 'Description (optional)',
        }

    def clean_name(self):
        """
        Extra validation for the name field.
        .strip() removes accidental spaces at start/end.
        .title() capitalizes properly: "einstein" → "Einstein"
        """
        name = self.cleaned_data.get('name')
        return name.strip().title()

    def clean_grade_level(self):
        grade_level = self.cleaned_data.get('grade_level')
        return grade_level.strip().title()