def sidebar_data(request):
    """
    This function runs on EVERY request.
    Whatever we return here becomes available
    in EVERY template automatically.

    We use this to pass the teacher's sections
    to the sidebar without touching every single view.

    If user is not logged in, return empty dict.
    """
    if not request.user.is_authenticated:
        return {}

    from sections.models import Section
    from students.models import Student

    # Get all sections for this teacher
    # We add student_count as an annotation so the
    # sidebar can show how many students are in each section
    sections = Section.objects.filter(
        teacher=request.user
    ).order_by('grade_level', 'name')

    # Build sidebar section list with student counts
    sidebar_sections = []
    for section in sections:
        count = Student.objects.filter(
            section=section,
            is_active=True
        ).count()
        sidebar_sections.append({
            'section':       section,
            'student_count': count,
        })

    return {
        'sidebar_sections': sidebar_sections,
    }