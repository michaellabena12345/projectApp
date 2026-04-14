from django import forms
from .models import AttendanceRecord, AttendanceSession


class AttendanceSessionForm(forms.Form):
    """
    This form is for SELECTING which section and date
    to take attendance for.

    Notice: this is a plain forms.Form, NOT a ModelForm.
    That's because we need custom logic to populate
    the section dropdown with only THIS teacher's sections.

    We pass the teacher (request.user) in __init__
    so we can filter the sections queryset.
    """

    section = forms.ModelChoiceField(
        # ModelChoiceField renders as a <select> dropdown
        # queryset will be set dynamically in __init__
        queryset=None,
        empty_label='-- Select a Section --',
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg',
        }),
        label='Select Section',
    )

    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-lg',
            'type': 'date',   # HTML5 date picker
        }),
        label='Attendance Date',
    )

    def __init__(self, teacher, *args, **kwargs):
        """
        We override __init__ to accept the teacher parameter.
        This lets us filter sections to only show THIS teacher's sections.

        Standard Django form __init__ signature:
          def __init__(self, *args, **kwargs)

        We ADD 'teacher' as the first parameter,
        then pass the rest to the parent with super().__init__().
        """
        # Extract teacher before passing to parent
        super().__init__(*args, **kwargs)

        # Import here to avoid circular imports
        from sections.models import Section

        # Only show THIS teacher's sections in the dropdown
        self.fields['section'].queryset = Section.objects.filter(teacher=teacher)


class AttendanceRecordForm(forms.ModelForm):
    """
    Form for ONE student's attendance record.
    Used inside a formset (multiple forms on one page).
    """

    class Meta:
        model = AttendanceRecord
        fields = ['status', 'remarks']

        widgets = {
            'status': forms.RadioSelect(attrs={
                'class': 'attendance-radio',
            }),
            'remarks': forms.TextInput(attrs={
                'class': 'form-control form-control-sm',
                'placeholder': 'Optional remarks...',
            }),
        }   