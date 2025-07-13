from django.shortcuts import render, redirect
from django.core.mail import send_mail
from .models import Application

def submit_application(request):
    if request.method == 'POST':
        app = Application.objects.create(
            first_name=request.POST['firstName'],
            last_name=request.POST['lastName'],
            email=request.POST['email'],
            contact=request.POST['contact'],
            resume=request.FILES['resume']
        )
        send_mail(
            'Application Received',
            f"Thank you {app.first_name}, we received your application!",
            'princevelasco56@gmail.com',
            [app.email],
            fail_silently=False,
        )
        return redirect('thank_you')
    return render(request, 'applicant_form.html')

def view_applications(request):
    applications = Application.objects.all()
    return render(request, 'view_applications.html', {
        'applications': applications,
        'status_choices': Application.STATUS_CHOICES
    })

def update_status(request, app_id):
    app = Application.objects.get(id=app_id)
    if request.method == 'POST':
        new_status = request.POST['status']
        app.status = new_status
        app.save()

        # Email logic for specific steps
        if new_status == 'demo_scheduled':
            send_mail(
                'Demo Teaching Schedule',
                f"Hi {app.first_name}, your demo is scheduled soon.",
                'princevelasco56@gmail.com',
                [app.email],
                fail_silently=False,
            )
        elif new_status == 'for_interview':
            send_mail(
                'Interview Scheduled',
                f"{app.first_name}, your interview is scheduled. Check your email.",
                'princevelasco56@gmail.com',
                [app.email],
                fail_silently=False,
            )
        elif new_status == 'failed':
            send_mail(
                'Application Result',
                f"Dear {app.first_name}, unfortunately you did not pass.",
                'princevelasco56@gmail.com',
                [app.email],
                fail_silently=False,
            )

    return redirect('view_applications')
def thank_you(request):
    return render(request, 'thank_you.html')
