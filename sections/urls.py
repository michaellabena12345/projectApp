from django.urls import path
from . import views

urlpatterns = [
    path('',              views.section_list,   name='section_list'),
    path('create/',       views.section_create, name='section_create'),
    path('<int:pk>/edit/',   views.section_edit,   name='section_edit'),
    path('<int:pk>/delete/', views.section_delete, name='section_delete'),
]