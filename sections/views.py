from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Section
from .forms import SectionForm


@login_required
def section_list(request):
    """
    Shows all sections belonging to the logged-in teacher.
    
    request.user = the currently logged-in teacher
    We filter sections so teachers only see THEIR OWN sections.
    """
    sections = Section.objects.filter(teacher=request.user)

    context = {
        'sections': sections,
        'total': sections.count(),
    }
    return render(request, 'section_list.html', context)


@login_required
def section_create(request):
    """
    Handles creating a new section.
    
    GET  → show empty form
    POST → validate and save the new section
    """
    form = SectionForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            # commit=False → create the object but DON'T save yet
            # We need to attach the teacher first
            section = form.save(commit=False)
            section.teacher = request.user  # set the teacher to current user
            
            # Check for duplicate before saving
            exists = Section.objects.filter(
                teacher=request.user,
                name=section.name,
                school_year=section.school_year
            ).exists()

            if exists:
                messages.error(
                    request,
                    f'You already have a section named "{section.name}" for {section.school_year}.'
                )
            else:
                section.save()
                messages.success(
                    request,
                    f'Section "{section}" created successfully!'
                )
                return redirect('section_list')

    context = {
        'form': form,
        'page_title': 'Create Section',
        'btn_label': 'Create Section',
    }
    return render(request, 'section_form.html', context)


@login_required
def section_edit(request, pk):
    """
    Edit an existing section.
    
    pk = primary key (the section's ID in the database)
    
    get_object_or_404 → gets the section OR returns a 404 error page
    We also check teacher=request.user so teachers can ONLY edit
    their OWN sections (security check).
    """
    section = get_object_or_404(Section, pk=pk, teacher=request.user)

    # Pre-fill the form with existing data
    form = SectionForm(request.POST or None, instance=section)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, f'Section "{section}" updated successfully!')
            return redirect('section_list')

    context = {
        'form': form,
        'section': section,
        'page_title': 'Edit Section',
        'btn_label': 'Save Changes',
    }
    return render(request, 'section_form.html', context)


@login_required
def section_delete(request, pk):
    """
    Delete a section.
    
    We use a confirmation page (GET shows confirmation,
    POST actually deletes). This prevents accidental deletion.
    """
    section = get_object_or_404(Section, pk=pk, teacher=request.user)

    if request.method == 'POST':
        name = str(section)
        section.delete()
        messages.success(request, f'Section "{name}" deleted.')
        return redirect('section_list')

    return render(request, 'section_confirm_delete.html', {'section': section})