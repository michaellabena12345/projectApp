from django.urls import path
from . import views

urlpatterns = [
    # List all students in a section
    # Example URL: /students/section/3/
    path(
        'section/<int:section_pk>/',
        views.student_list,
        name='student_list'
    ),

    # Add a student to a section
    # Example URL: /students/section/3/add/
    path(
        'section/<int:section_pk>/add/',
        views.student_create,
        name='student_create'
    ),

    # Edit a specific student
    # Example URL: /students/section/3/edit/7/
    path(
        'section/<int:section_pk>/edit/<int:student_pk>/',
        views.student_edit,
        name='student_edit'
    ),

    # Delete a specific student
    # Example URL: /students/section/3/delete/7/
    path(
        'section/<int:section_pk>/delete/<int:student_pk>/',
        views.student_delete,
        name='student_delete'
    ),
]