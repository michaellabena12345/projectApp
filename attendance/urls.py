from django.urls import path
from . import views

urlpatterns = [

    # Step 1: Select section and date
    # URL: /attendance/
    path(
        '',
        views.attendance_select,
        name='attendance_select'
    ),

    # Step 2: Mark attendance for a section on a date
    # URL: /attendance/mark/3/2025-01-15/
    # <int:section_pk> = section ID
    # <str:date_str>   = date as string "2025-01-15"
    path(
        'mark/<int:section_pk>/<str:date_str>/',
        views.attendance_mark,
        name='attendance_mark'
    ),

    # View completed attendance session
    # URL: /attendance/session/7/
    path(
        'session/<int:session_pk>/',
        views.attendance_detail,
        name='attendance_detail'
    ),

    # View attendance history for a section
    # URL: /attendance/history/3/
    path(
        'history/<int:section_pk>/',
        views.attendance_history,
        name='attendance_history'
    ),

]