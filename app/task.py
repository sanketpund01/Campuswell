from celery import shared_task
from django.core.mail import send_mail
from .models import Appointment

@shared_task
def send_appointment_reminder(appt_id):
    appt = Appointment.objects.get(pk=appt_id)
    # implement email sending (requires email settings)
    send_mail('Upcoming appointment', 'Your appointment is soon.', 'from@example.com', [appt.counsellor.contact])
