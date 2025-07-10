from django.http import HttpResponse
from .models import Application
from django.shortcuts import render

def submit_application(request):
    if request.method == 'POST':
        first_name = request.POST.get('firstName')
        middle_name = request.POST.get('middleName')
        last_name = request.POST.get('lastName')
        suffix = request.POST.get('suffix')
        email = request.POST.get('email')
        contact = request.POST.get('contact')

        Application.objects.create(
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            suffix=suffix,
            email=email,
            contact=contact
        )

        return HttpResponse("Application submitted!")
    return render(request, 'tailwind-template.html')


def tailwind_template_view(request):
    return render(request, 'tailwind-template.html')

def view_applications(request):
    print("📥 View applications called")
    applications = Application.objects.all()
    return render(request, 'view_applications.html', {'applications': applications})
