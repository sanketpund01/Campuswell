from django import forms
from .models import Appointment, PeerPost

class BookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['counsellor', 'preferred_date', 'note']
        widgets = {'preferred_date': forms.DateTimeInput(attrs={'type':'datetime-local'})}

class PeerPostForm(forms.ModelForm):
    class Meta:
        model = PeerPost
        fields = ['title','content']
