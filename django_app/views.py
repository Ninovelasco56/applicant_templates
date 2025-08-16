from datetime import datetime, timedelta
import random
import string
from django.db.models import Prefetch

from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.db.models import Case, When, Value, IntegerField
from django.utils import timezone
from django.conf import settings

from .models import (
    Application,
    Education,
    WorkExperience,
    EmergencyContact,
    DocumentChecklist,
    ApplicantFile,
    FacultyRequest
)


def faculty_request_view(request):
    if request.method == 'POST':
        name = request.POST.get('professor_name')
        request_type = request.POST.get('request_type')
        purpose = request.POST.get('purpose')
        makeup_date = request.POST.get('makeup_date') or None
        makeup_time = request.POST.get('makeup_time') or None

        FacultyRequest.objects.create(
            professor_name=name,
            request_type=request_type,
            purpose=purpose,
            makeup_date=makeup_date,
            makeup_time=makeup_time,
        )
        return render(request, 'faculty_request_form.html', {'name': name})
    
    return render(request, 'faculty_request_form.html')

def admin_request_list(request):
    profs = FacultyRequest.objects.values_list('professor_name', flat=True).distinct()
    return render(request, 'admin_request_list.html', {'profs': profs})

def admin_view_requests(request, name):
    requests = FacultyRequest.objects.filter(professor_name=name)
    return render(request, 'admin_prof_requests.html', {'requests': requests, 'prof_name': name})

def update_request_status(request, request_id, action):
    req = FacultyRequest.objects.get(id=request_id)
    req.status = action
    req.save()

    # Email faculty (hardcoded as per instruction)
    send_mail(
        subject=f'Request {action.capitalize()}',
        message=f'Hello {req.professor_name},\n\nYour request for "{req.get_request_type_display()}" has been {action}.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[req.email],
        fail_silently=False,
    )

    return redirect('admin_view_requests', name=req.professor_name)

def applicant_detail(request, app_id):
    app = get_object_or_404(Application, id=app_id)
    education = Education.objects.filter(application=app)
    work = WorkExperience.objects.filter(application=app)
    emergency = EmergencyContact.objects.filter(application=app).first()
    documents = DocumentChecklist.objects.filter(application=app)
    files = ApplicantFile.objects.filter(application=app)

    context = {
        'app': app,
        'education': education,
        'work': work,
        'emergency': emergency,
        'documents': documents,
        'files': files,
    }
    return render(request, 'applicant_detail.html', context)

def aplicantes(request):
    
    applicants = Application.objects.select_related('emergency_contact').prefetch_related(
        'educations',
        'work_experiences',
        'documents',
        'files',
    ).all().order_by('-created_at')

    return render(request, 'aplicantes.html', {
        'applicants': applicants
    })




#     if request.method == 'POST':
#         app = Application.objects.create(
#             first_name=request.POST['firstName'],
#             last_name=request.POST['lastName'],
#             email=request.POST['email'],
#             contact=request.POST['contact'],
#             resume=request.FILES['resume']
#         )

#         send_mail(
#             'Application Received',
#             f"Thank you {app.first_name}, we received your application!",
#             'princevelasco56@gmail.com',
#             [app.email],
#             fail_silently=False,
#         )

#         return redirect('thank_you')

#     return render(request, 'applicant_form.html')


def submit_application(request):
    if request.method == 'POST':
        # Main Application
        app = Application.objects.create(
            first_name=request.POST['firstName'],
            last_name=request.POST['lastName'],
            suffix=request.POST.get('suffix', ''),
            email=request.POST['email'],
            contact=request.POST['contact'],
            address=request.POST.get('address', '')
        )

        # Education
        for edu in request.POST.getlist('education[]'):
            if edu.strip():
                Education.objects.create(application=app, detail=edu)

        # Work
        for work in request.POST.getlist('work[]'):
            if work.strip():
                WorkExperience.objects.create(application=app, detail=work)

        # Emergency Contact
        EmergencyContact.objects.create(
            application=app,   # ✅ use the instance you just created
            full_name=request.POST.get('name'),
            phone=request.POST.get('number'),
            relationship=request.POST.get('relationship')
        )


        # Files
        files_map = {
            'resume': 'Resume',
            'diploma': 'Diploma',
            'tor': 'TOR',
            'psa': 'PSA',
        }
        for field, doc_type in files_map.items():
            file = request.FILES.get(field)
            if file:
                ApplicantFile.objects.create(application=app, file_type=doc_type, file=file)

        # Optional Certificates
        for cert in request.FILES.getlist('certificates[]'):
            ApplicantFile.objects.create(application=app, file_type='Certificate', file=cert)

        # Send confirmation email
        send_mail(
            'Application Received',
            f"Thank you {app.first_name}, we received your application!",
            'princevelasco56@gmail.com',
            [app.email],
            fail_silently=False,
        )

        return render(request, 'applicant_form.html')

    return render(request, 'applicant_form.html')


def view_applications(request):
    sort = request.GET.get('sort', '-created_at')   # default sort by newest
    status_filter = request.GET.get('status')       # status filter value
    date_filter = request.GET.get('date')           # date filter value

    qs = Application.objects.all()

    # --- Status Filter ---
    if status_filter:
        qs = qs.filter(status=status_filter)

    # --- Date Range Filter ---
    if date_filter == 'today':
        qs = qs.filter(created_at__date=datetime.today().date())
    elif date_filter == 'week':
        week_ago = datetime.now() - timedelta(days=7)
        qs = qs.filter(created_at__gte=week_ago)
    elif date_filter == 'month':
        month_ago = datetime.now() - timedelta(days=30)
        qs = qs.filter(created_at__gte=month_ago)
    elif date_filter == 'year':
        year_ago = datetime.now() - timedelta(days=365)
        qs = qs.filter(created_at__gte=year_ago)

    # --- Sorting ---
    if sort == 'first_name':
        qs = qs.order_by('first_name')
    elif sort == '-first_name':
        qs = qs.order_by('-first_name')
    elif sort == 'created_at':
        qs = qs.order_by('created_at')
    elif sort == '-created_at':
        qs = qs.order_by('-created_at')
    elif sort == 'status':
        # Custom status sorting order
        status_order = ['pending', 'demo_scheduled', 'for_interview', 'psych_test', 'hired', 'failed']
        status_ordering = Case(
            *[When(status=s, then=Value(i)) for i, s in enumerate(status_order)],
            output_field=IntegerField()
        )
        qs = qs.annotate(status_priority=status_ordering).order_by('status_priority', 'created_at')

    return render(request, 'view_applications.html', {
        'applications': qs,
        'status_choices': Application.STATUS_CHOICES,
        'current_sort': sort,
        'status_filter': status_filter,
        'date_filter': date_filter
    })

def update_status(request, app_id):
    app = Application.objects.get(id=app_id)

    if request.method == 'POST':
        new_status = request.POST['status']
        app.status = new_status

        scheduled_date_str = request.POST.get('scheduled_date')

        if new_status in ['for_interview', 'demo_scheduled', 'psych_test'] and scheduled_date_str:
            app.scheduled_date = scheduled_date_str
            app.save()

            readable_date = timezone.datetime.strptime(
                scheduled_date_str, "%Y-%m-%dT%H:%M"
            ).strftime('%B %d, %Y %I:%M %p')

            subject_map = {
                'for_interview': 'Interview Scheduled',
                'demo_scheduled': 'Demo Teaching Schedule',
                'psych_test': 'Psychological Test Schedule'
            }

            message_map = {
                'for_interview': f"Hi {app.first_name}, your interview is scheduled on {readable_date}.",
                'demo_scheduled': f"Hi {app.first_name}, your demo teaching session is scheduled on {readable_date}.",
                'psych_test': (
                    f"Hi {app.first_name}, your psychological test is scheduled on {readable_date}.\n\n"
                    f"After completing the test, please upload your result here:\n"
                    f"http://localhost:8000/upload-psych-result/{app.id}/"
                )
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

            elif new_status == 'pending_docs':
                send_mail(
                    'Pending Documents',
                    f"Hi {app.first_name}, please submit the required documents to proceed with your application.",
                    'princevelasco56@gmail.com',
                    [app.email],
                    fail_silently=False,
                )

            elif new_status == 'hired':
                if not User.objects.filter(username=app.email).exists():
                    random_password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))

                    User.objects.create_user(
                        username=app.email,
                        email=app.email,
                        password=random_password,
                        first_name=app.first_name,
                        last_name=app.last_name
                    )

                    send_mail(
                        'You Are Hired! 🎉',
                        f"""Congrats {app.first_name}! Your account has been created. ✅

Username: {app.email}
Password: {random_password}

Login here 👉 http://localhost:8000/sample-login/ 👈""",
                        'princevelasco56@gmail.com',
                        [app.email],
                        fail_silently=False,
                    )

    return redirect('aplicantes')

def thank_you(request):
    return render(request, 'thank_you.html')

def custom_login(request):
    if request.method == 'POST':
        email = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=email, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')

def sample_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name or "User"}! You are now logged in.')
            return render(request, 'view_applications.html')
        else:
            messages.error(request, '❌ Invalid email or password.')

    return render(request, 'sample_login.html')

def view_applicants(request):
    sort_by = request.GET.get('sort', '-created_at')
    status_filter = request.GET.get('status')

    applicants = Application.objects.all().order_by(sort_by)

    if status_filter:
        applicants = applicants.filter(status=status_filter)

    # ✅ This will include related models
    applicants = Application.objects.prefetch_related(
    'educations', 
    'work_experiences', 
    'documents', 
    'files'  # changed from 'applicantfile_set' to 'files'
)


    context = {
        'applicants': applicants,
        'current_sort': sort_by,
        'status_filter': status_filter,
    }
    return render(request, 'view_applicants.html', context)
