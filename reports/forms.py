from django import forms


class ReportFilterForm(forms.Form):
    """
    Form for selecting which section and month to generate a report for.

    This is a plain forms.Form (not ModelForm) because we are not
    saving anything to the database — we are just filtering data.

    We pass the teacher in __init__ so we can populate the section
    dropdown with only THEIR sections, same pattern as attendance.
    """

    section = forms.ModelChoiceField(
        queryset=None,  # Set dynamically in __init__
        empty_label='-- Select a Section --',
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg',
        }),
        label='Section',
    )

    # Month field: renders as <input type="month">
    # This gives a month/year picker in the browser
    # Value format: "2025-01" (YYYY-MM)
    month = forms.CharField(
        widget=forms.DateInput(attrs={
            'class': 'form-control form-control-lg',
            'type': 'month',  # HTML5 month picker
        }),
        label='Month',
    )

    def __init__(self, teacher, *args, **kwargs):
        """
        Accept teacher so we can filter sections to
        only show this teacher's own sections.
        """
        super().__init__(*args, **kwargs)

        from sections.models import Section
        self.fields['section'].queryset = Section.objects.filter(
            teacher=teacher
        )

    def clean_month(self):
        """
        Validate and parse the month string.

        The browser sends "2025-01" — we need to convert
        this into year=2025, month=1 that we can use in queries.

        We return the raw string and parse it in the view.
        """
        month_str = self.cleaned_data.get('month', '').strip()

        if not month_str:
            raise forms.ValidationError('Please select a month.')

        # Validate format is YYYY-MM
        try:
            parts = month_str.split('-')
            if len(parts) != 2:
                raise ValueError
            year = int(parts[0])
            month = int(parts[1])
            if not (1 <= month <= 12):
                raise ValueError
            if not (2000 <= year <= 2100):
                raise ValueError
        except (ValueError, IndexError):
            raise forms.ValidationError('Invalid month format.')

        return month_str