from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from accounts import views as account_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('dashboard/', account_views.dashboard_view, name='dashboard'),
    path('sections/', include('sections.urls')),
    path('students/', include('students.urls')), 
    path('attendance/', include('attendance.urls')),
    path('reports/', include('reports.urls')),  
    path('', RedirectView.as_view(url='/login/')),
]
