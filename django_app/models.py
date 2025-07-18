from django.db import models
from django.db import models

class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('demo_scheduled', 'Demo Scheduled'),
        ('for_interview', 'For Interview'),
        ('psych_test', 'Psych Test'),
        ('hired', 'Hired'),
        ('failed', 'Failed'),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    contact = models.CharField(max_length=20)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    interview_date = models.DateTimeField(null=True, blank=True)  # You added this
    created_at = models.DateTimeField(auto_now_add=True)          # ✅ You missed this part
    scheduled_date = models.DateTimeField(null=True, blank=True)


    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class ApplicantFile(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE)
    file_type = models.CharField(max_length=50)
    file = models.FileField(upload_to='applicant_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

interview_date = models.DateTimeField(null=True, blank=True)
created_at = models.DateTimeField(auto_now_add=True)  # For sorting by date applied
