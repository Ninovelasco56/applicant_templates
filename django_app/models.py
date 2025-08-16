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
    suffix = models.CharField(max_length=20, blank=True)
    email = models.EmailField()
    contact = models.CharField(max_length=20)
    address = models.CharField(max_length=255, null=True, blank=True)

    # ✅ Educational Background (related table handles multiple entries)
    # ✅ Work Experience (related table handles multiple entries)

    # ✅ Emergency Contact Info
    emergency_contact_name = models.CharField(max_length=100, null=True, blank=True)
    emergency_contact_number = models.CharField(max_length=15, null=True, blank=True)
    emergency_relationship = models.CharField(max_length=50, null=True, blank=True)

    # Application model
    department = models.CharField(max_length=50, null=True, blank=True)  # made optional
    # ✅ File uploads
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    diploma = models.FileField(upload_to='diplomas/', null=True, blank=True)
    tor = models.FileField(upload_to='tors/', null=True, blank=True)
    psa = models.FileField(upload_to='psa/', null=True, blank=True)
    certificates = models.FileField(upload_to='certificates/', null=True, blank=True)

    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    interview_date = models.DateTimeField(null=True, blank=True)
    scheduled_date = models.DateTimeField(null=True, blank=True)
    consent_given = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



class ApplicantFile(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='files')  # ✅ renamed
    file_type = models.CharField(max_length=50, default="Unknown")
    file = models.FileField(upload_to='applicant_files/', null=True, blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)


class Education(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='educations')
    detail = models.CharField(max_length=255, null=True, blank=True)



class WorkExperience(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='work_experiences')
    detail = models.CharField(max_length=255)

class EmergencyContact(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='emergency_contact')

    full_name = models.CharField(max_length=100, null=True, blank=True)  # made optional
    phone = models.CharField(max_length=11, null=True, blank=True)       # made optional
    relationship = models.CharField(max_length=50, null=True, blank=True)


class DocumentChecklist(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50, null=True, blank=True)




class FacultyRequest(models.Model):
    REQUEST_CHOICES = [
        ('dtr', 'Copy of Daily Time Record'),
        ('deliverables', 'Copy of Deliverables'),
        ('teaching_assignment', 'Copy of Teaching Assignment'),
        ('makeup_class', 'Schedule of Makeup Class'),
    ]

    professor_name = models.CharField(max_length=100)
    email = models.EmailField(default='ninofidelrobles@gmail.com')
    request_type = models.CharField(max_length=50, choices=REQUEST_CHOICES)
    purpose = models.TextField()
    makeup_date = models.DateField(null=True, blank=True)
    makeup_time = models.TimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=[('pending', 'Pending'), ('approved', 'Approved'), ('declined', 'Declined')], default='pending')

    def __str__(self):
        return f"{self.professor_name} - {self.request_type}"
