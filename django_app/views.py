from django.shortcuts import render, redirect
from django.core.mail import send_mail
from .models import Application
from django.contrib.auth.models import User
from django.db.models import Case, When, Value, IntegerField
from django.utils import timezone
from datetime import datetime, timedelta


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

# def view_applications(request):
    
#     applications = Application.objects.all()
#     return render(request, 'view_applications.html', {
#         'applications': applications,
#         'status_choices': Application.STATUS_CHOICES
#     })


# def view_applications(request):
#     status_order = ['pending', 'demo_scheduled', 'for_interview', 'psych_test', 'hired', 'failed']
#     status_ordering = Case(
#         *[When(status=status, then=Value(index)) for index, status in enumerate(status_order)],
#         output_field=IntegerField()
#     )
#     applications = Application.objects.annotate(
#         status_priority=status_ordering
#     ).order_by('status_priority', 'created_at')  # oldest first within each status

#     return render(request, 'view_applications.html', {
#         'applications': applications,
#         'status_choices': Application.STATUS_CHOICES
#     })

def view_applications(request):
    sort = request.GET.get('sort', 'status')  # default sort by status
    date_filter = request.GET.get('date')  # today, week, month, year

    # Step 1: Start with all applications
    qs = Application.objects.all()

    # Step 2: Date filtering
    if date_filter == 'today':
        qs = qs.filter(created_at__date=datetime.today())
    elif date_filter == 'week':
        week_ago = datetime.now() - timedelta(days=7)
        qs = qs.filter(created_at__gte=week_ago)
    elif date_filter == 'month':
        month_ago = datetime.now() - timedelta(days=30)
        qs = qs.filter(created_at__gte=month_ago)
    elif date_filter == 'year':
        year_ago = datetime.now() - timedelta(days=365)
        qs = qs.filter(created_at__gte=year_ago)

    # Step 3: Sorting
    if sort == 'name':
        qs = qs.order_by('last_name', 'first_name')
    elif sort == 'date':
        qs = qs.order_by('-created_at')
    else:
        # Custom status ordering
        status_order = ['pending', 'demo_scheduled', 'for_interview', 'psych_test', 'hired', 'failed']
        status_ordering = Case(
            *[When(status=status, then=Value(index)) for index, status in enumerate(status_order)],
            output_field=IntegerField()
        )
        qs = qs.annotate(status_priority=status_ordering).order_by('status_priority', 'created_at')

    # Final render
    return render(request, 'view_applications.html', {
        'applications': qs,
        'status_choices': Application.STATUS_CHOICES
    })


# def update_status(request, app_id):
    
#     app = Application.objects.get(id=app_id)
    
#     if request.method == 'POST':
#         new_status = request.POST['status']
#         app.status = new_status
#         app.save()

        
#         # Email logic for specific steps
#         if new_status == 'demo_scheduled':
#             send_mail(
#                 'Demo Teaching Schedule',
#                 f"Hi {app.first_name}, your demo is scheduled soon.",
#                 'princevelasco56@gmail.com',
#                 [app.email],
#                 fail_silently=False,
#             )
#         elif new_status == 'for_interview':
#             # Sample: Auto-set interview 2 days from now (for now)
#             interview_date = timezone.now() + timezone.timedelta(days=2)
#             app.interview_date = interview_date
#             app.save()
#             send_mail(
#                 'Interview Scheduled',
#                 f"{app.first_name}, your interview is scheduled on {interview_date.strftime('%Y-%m-%d %I:%M %p')}.",
#                 'princevelasco56@gmail.com',
#                 [app.email],
#                 fail_silently=False,
#             )
#         elif new_status == 'failed':
#             send_mail(
#                 'Application Result',
#                 f"Dear {app.first_name}, unfortunately you did not pass.",
#                 'princevelasco56@gmail.com',
#                 [app.email],
#                 fail_silently=False,
#             )
#         elif new_status == 'hired':
#     # Auto-create Django user account if not already exists
#             if not User.objects.filter(username=app.email).exists():
#                 full_name = f"{app.first_name}{app.last_name}".replace(" ", "").lower()
#                 default_password = f"{full_name}1234"
#                 User.objects.create_user(
#                     username=app.email,
#                     email=app.email,
#                     password=default_password,
#                     first_name=app.first_name,
#                     last_name=app.last_name
#                 )
#                 # Optional: Send email with login details
#                 send_mail(
#                     'You Are Hired!',
#                     f"Congrats {app.first_name}! Your account has been created.\n\nUsername: {app.email}\nPassword: {default_password}",
#                     'princevelasco56@gmail.com',
#                     [app.email],
#                     fail_silently=False,
#                 )


    

#     return redirect('view_applications')

def update_status(request, app_id):
    app = Application.objects.get(id=app_id)

    if request.method == 'POST':
        new_status = request.POST['status']
        app.status = new_status

        scheduled_date_str = request.POST.get('scheduled_date')
        if new_status in ['for_interview', 'demo_scheduled', 'psych_test'] and scheduled_date_str:
            app.scheduled_date = scheduled_date_str
            app.save()

            readable_date = timezone.datetime.strptime(scheduled_date_str, "%Y-%m-%dT%H:%M").strftime('%B %d, %Y %I:%M %p')

            subject_map = {
                'for_interview': 'Interview Scheduled',
                'demo_scheduled': 'Demo Teaching Schedule',
                'psych_test': 'Psychological Test Schedule'
            }

            message_map = {
                'for_interview': f"Hi {app.first_name}, your interview is scheduled on {readable_date}.",
                'demo_scheduled': f"Hi {app.first_name}, your demo teaching session is scheduled on {readable_date}.",
                'psych_test': f"Hi {app.first_name}, your psych test is scheduled on {readable_date}."
            }

            send_mail(
                subject_map[new_status],
                message_map[new_status],
                'princevelasco56@gmail.com',
                [app.email],
                fail_silently=False,
            )
        else:
            app.save()
            if new_status == 'failed':
                send_mail(
                    'Application Result',
                    f"Dear {app.first_name}, unfortunately you did not pass.",
                    'princevelasco56@gmail.com',
                    [app.email],
                    fail_silently=False,
                )
            elif new_status == 'hired':
                if not User.objects.filter(username=app.email).exists():
                    full_name = f"{app.first_name}{app.last_name}".replace(" ", "").lower()
                    default_password = f"{full_name}1234"
                    User.objects.create_user(
                        username=app.email,
                        email=app.email,
                        password=default_password,
                        first_name=app.first_name,
                        last_name=app.last_name
                    )
                    send_mail(
                        'You Are Hired!',
                        f"Congrats {app.first_name}! Your account has been created.\n\nUsername: {app.email}\nPassword: {default_password}",
                        'princevelasco56@gmail.com',
                        [app.email],
                        fail_silently=False,
                    )

    return redirect('view_applications')

def thank_you(request):
    return render(request, 'thank_you.html')
