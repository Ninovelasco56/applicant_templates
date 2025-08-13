from django.urls import path
from . import views
from .views import submit_application, view_applications, view_applicants, update_status, thank_you, applicant_detail, sample_login_view, aplicantes, faculty_request_view, admin_request_list, admin_view_requests    

urlpatterns = [
    path('', views.submit_application, name='submit_application'),
    path('applications/', views.view_applications, name='view_applications'),
    path('applications/<int:app_id>/status/', views.update_status, name='update_status'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('sample-login/', views.sample_login_view, name='sample-login'),
    path('applicants/', views.view_applicants, name='view_applicants'),
    path('applicant/<int:app_id>/', views.applicant_detail, name='applicant_detail'),
    path ('aplicantes/', views.aplicantes, name='aplicantes'),
    path('faculty-request/', views.faculty_request_view, name='faculty_request_form'),
    path('admin-requests/', views.admin_request_list, name='admin_request_list'),
    path('admin-requests/<str:name>/', views.admin_view_requests, name='admin_view_requests'),
    path('admin-requests/<int:request_id>/<str:action>/', views.update_request_status, name='update_request_status'),
]