from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class StudentProfile(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    pseudo_id = models.UUIDField(default=uuid.uuid4, editable=False)
    display_name = models.CharField(max_length=100, blank=True)
    college = models.CharField(max_length=200, blank=True)
    preferred_language = models.CharField(max_length=8, default='en')
    is_volunteer = models.BooleanField(default=False)

    def __str__(self):
        return self.display_name or f"Student-{self.pseudo_id.hex[:6]}"

class ScreeningResult(models.Model):
    profile = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    phq9 = models.JSONField(blank=True, null=True)
    gad7 = models.JSONField(blank=True, null=True)
    ghq = models.JSONField(blank=True, null=True)
    score_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    anonymized = models.BooleanField(default=True)

class Counsellor(models.Model):
    name = models.CharField(max_length=200)
    department = models.CharField(max_length=200, blank=True)
    contact = models.CharField(max_length=100, blank=True)
    campus_location = models.CharField(max_length=300, blank=True)
    is_available = models.BooleanField(default=True)
    def __str__(self): return self.name

class Appointment(models.Model):
    profile = models.ForeignKey(StudentProfile, on_delete=models.SET_NULL, null=True)
    counsellor = models.ForeignKey(Counsellor, on_delete=models.SET_NULL, null=True)
    preferred_date = models.DateTimeField()
    booked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[('pending','Pending'),('confirmed','Confirmed'),('cancelled','Cancelled')], default='pending')
    note = models.TextField(blank=True)

class Resource(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    content_type = models.CharField(max_length=30, choices=[('video','Video'),('audio','Audio'),('article','Article'),('guide','Guide')])
    file = models.FileField(upload_to='resources/', blank=True, null=True)
    language = models.CharField(max_length=8, default='en')
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=True)

class PeerPost(models.Model):
    profile = models.ForeignKey(StudentProfile, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_pinned = models.BooleanField(default=False)
    flagged = models.BooleanField(default=False)
    moderated = models.BooleanField(default=False)

class ChatSession(models.Model):
    profile = models.ForeignKey(StudentProfile, on_delete=models.SET_NULL, null=True)
    session_id = models.UUIDField(default=uuid.uuid4, editable=False)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    escalated = models.BooleanField(default=False)

class ChatMessage(models.Model):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    sender = models.CharField(max_length=50, choices=[('user','user'),('bot','bot'),('counsellor','counsellor')])
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    

class Booking(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    mobile = models.CharField(max_length=15, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    
    # Email verification fields
    email_verified = models.BooleanField(default=False)
    otp = models.CharField(max_length=6, blank=True, null=True)
    otp_created_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.date} {self.time}"
