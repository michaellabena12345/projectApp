from django.urls import path
from . import views

urlpatterns = [

    # Step 1: Select section and month
    # URL: /reports/
    path(
        '',
        views.report_select,
        name='report_select'
    ),

    # Step 2: View the monthly report
    # URL: /reports/monthly/3/2025-01/
    # <int:section_pk> = section ID
    # <str:month_str>  = "2025-01"
    path(
        'monthly/<int:section_pk>/<str:month_str>/',
        views.report_monthly,
        name='report_monthly'
    ),

]