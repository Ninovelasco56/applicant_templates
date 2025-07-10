# django_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    
    path('', views.tailwind_template_view, name='tailwind_template'),
    path('submit/', views.submit_application, name='submit_application'),
    path('applications/', views.view_applications, name='view_applications'),

]
