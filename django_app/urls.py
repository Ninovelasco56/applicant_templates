from django.urls import path
from . import views
from .views import submit_application, view_applications, update_status, thank_you

urlpatterns = [
    path('', views.submit_application, name='submit_application'),
    path('applications/', views.view_applications, name='view_applications'),
    path('applications/<int:app_id>/status/', views.update_status, name='update_status'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('sample-login/', views.sample_login_view, name='sample-login'),
    path('applicants/', views.view_applicants, name='view_applicants'),


]
