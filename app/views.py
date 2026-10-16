from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Resource, Counsellor, Appointment, StudentProfile, ChatSession, ChatMessage, PeerPost
from .forms import BookingForm, PeerPostForm
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
from .serializers import ChatMessageSerializer
from .models import Post
from .models import Booking
import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import os
from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponseNotFound
from django.http import JsonResponse
from .bot import ask_local_ai
import json



def home(request):
    featured_resources = Resource.objects.filter(published=True)[:6]
    return render(request, 'home.html', {'resources': featured_resources})

def resources_list(request):
    qs = Resource.objects.filter(published=True).order_by('-created_at')
    return render(request, 'resources/list.html', {'resources': qs})

def resource_detail(request, pk):
    res = get_object_or_404(Resource, pk=pk)
    return render(request, 'resources/detail.html', {'resource': res})


import random
from django.utils import timezone
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.urls import reverse

def generate_otp():
    return f"{random.randint(100000, 999999)}"

def send_verification_email(request, booking):
    # Construct the verification URL dynamically
    verify_url = request.build_absolute_uri(reverse('booking_verify', args=[booking.id])) + f"?otp={booking.otp}"
    
    context = {
        'booking': booking,
        'otp': booking.otp,
        'verify_url': verify_url,
    }
    
    html_content = render_to_string('emails/verification_email.html', context)
    text_content = strip_tags(html_content)
    
    subject = "Verify Your Counselling Session Booking - CampusWell"
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [booking.email]
    
    msg = EmailMultiAlternatives(subject, text_content, email_from, recipient_list)
    msg.attach_alternative(html_content, "text/html")
    msg.send()

def send_booking_success_email(booking):
    context = {
        'booking': booking,
        'support_email': settings.EMAIL_HOST_USER,
    }
    
    html_content = render_to_string('emails/success_email.html', context)
    text_content = strip_tags(html_content)
    
    subject = f"Booking Confirmed! [ID: #{booking.id}] - CampusWell"
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [booking.email]
    
    msg = EmailMultiAlternatives(subject, text_content, email_from, recipient_list)
    msg.attach_alternative(html_content, "text/html")
    msg.send()

def booking(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        date = request.POST.get('date')
        description = request.POST.get('description')

        # Generate OTP
        otp = generate_otp()

        # Save booking with email_verified=False
        booking_obj = Booking.objects.create(
            name=name,
            email=email,
            mobile=mobile,
            date=date,
            description=description,
            message=description,
            email_verified=False,
            otp=otp,
            otp_created_at=timezone.now()
        )

        # Send verification email
        try:
            send_verification_email(request, booking_obj)
            messages.success(request, "A verification code has been sent to your email. Please enter it below to confirm your booking.")
        except Exception as e:
            messages.warning(request, f"Booking created, but there was an issue sending the verification email: {e}. You can request a new code below.")

        return redirect('booking_verify', booking_id=booking_obj.id)
    
    return render(request, 'booking.html')

def booking_verify(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    
    # 1. Handle GET automatic verification via link: /booking/verify/<id>/?otp=<otp>
    otp_param = request.GET.get('otp')
    if otp_param:
        if booking_obj.email_verified:
            messages.info(request, "Your booking has already been verified!")
            return redirect('booking_success')
        
        # Check if OTP has expired (10 minutes)
        expiry_limit = timezone.now() - timezone.timedelta(minutes=10)
        if booking_obj.otp_created_at and booking_obj.otp_created_at < expiry_limit:
            messages.error(request, "The verification link has expired. Please request a new code.")
            return render(request, 'booking_verify.html', {'booking': booking_obj})
            
        if booking_obj.otp == otp_param:
            booking_obj.email_verified = True
            booking_obj.otp = None
            booking_obj.otp_created_at = None
            booking_obj.save()
            
            # ====== SEND SMS (original logic preserved) =========
            try:
                send_sms(booking_obj.mobile, booking_obj.name, booking_obj.date)
            except Exception as e:
                print(f"SMS delivery error: {e}")
                
            # ====== SEND SUCCESS EMAIL =========
            try:
                send_booking_success_email(booking_obj)
            except Exception as e:
                print(f"Email delivery error: {e}")
                
            messages.success(request, "Your email has been verified and your booking is confirmed!")
            return redirect('booking_success')
        else:
            messages.error(request, "Invalid verification link/code.")
            
    # 2. Handle POST manual verification form submission
    if request.method == "POST":
        if booking_obj.email_verified:
            messages.info(request, "Your booking has already been verified!")
            return redirect('booking_success')
            
        entered_otp = request.POST.get('otp', '').strip()
        
        # Check if OTP has expired
        expiry_limit = timezone.now() - timezone.timedelta(minutes=10)
        if booking_obj.otp_created_at and booking_obj.otp_created_at < expiry_limit:
            messages.error(request, "The verification code has expired. Please request a new one.")
            return render(request, 'booking_verify.html', {'booking': booking_obj})
            
        if booking_obj.otp == entered_otp:
            booking_obj.email_verified = True
            booking_obj.otp = None
            booking_obj.otp_created_at = None
            booking_obj.save()
            
            # ====== SEND SMS (original logic preserved) =========
            try:
                send_sms(booking_obj.mobile, booking_obj.name, booking_obj.date)
            except Exception as e:
                print(f"SMS delivery error: {e}")
                
            # ====== SEND SUCCESS EMAIL =========
            try:
                send_booking_success_email(booking_obj)
            except Exception as e:
                print(f"Email delivery error: {e}")
                
            messages.success(request, "Your email has been verified and your booking is confirmed!")
            return redirect('booking_success')
        else:
            messages.error(request, "Invalid verification code. Please try again.")

    return render(request, 'booking_verify.html', {'booking': booking_obj})

def booking_resend(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    
    if booking_obj.email_verified:
        messages.info(request, "Your booking is already confirmed.")
        return redirect('booking_success')
        
    # Generate new OTP & update timestamp
    new_otp = generate_otp()
    booking_obj.otp = new_otp
    booking_obj.otp_created_at = timezone.now()
    booking_obj.save()
    
    # Send verification email
    try:
        send_verification_email(request, booking_obj)
        messages.success(request, "A new verification code has been sent to your email.")
    except Exception as e:
        messages.error(request, f"Failed to send email: {e}. Please ensure your email is correct.")
        
    return redirect('booking_verify', booking_id=booking_obj.id)

def booking_success(request):
    return render(request, 'booking_success.html')

def forum_list(request):
    posts = PeerPost.objects.filter(moderated=False).order_by('-created_at')
    return render(request, 'forum/list.html', {'posts': posts})

@login_required
def forum_create(request):
    profile,_ = StudentProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = PeerPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.profile = profile
            post.save()
            return redirect('forum-list')
    else:
        form = PeerPostForm()
    return render(request, 'forum/create.html', {'form': form})


# Dummy AI chatbot function (replace this with your AI logic)
def get_chatbot_response(user_message):
    # For example, echo the user message with a reply
    return f"AI says: You said '{user_message}'"

@csrf_exempt
def chat_send(request):
    if request.method == "POST":
        data = json.loads(request.body)
        message = data.get("message")
        # Process the message and generate a response
        response = {"reply": "This is the AI reply to: " + message}
        return JsonResponse(response)
    else:
        return JsonResponse({"error": "Only POST method allowed"}, status=405)


@api_view(['GET'])
def chat_history(request, session_id):
    session = ChatSession.objects.filter(session_id=session_id).first()
    msgs = ChatMessage.objects.filter(session=session).order_by('created_at')
    return Response(ChatMessageSerializer(msgs, many=True).data)

def forum_detail(request, pk):
    post = get_object_or_404(PeerPost, id=pk)
    return render(request, "forum/detail.html", {"post": post})




# Duplicate booking view removed; logic combined above


def send_sms(mobile, name, date):
    api_key = os.getenv('FAST2SMS_API_KEY')
    if not api_key:
        return

    url = "https://www.fast2sms.com/dev/bulkV2"

    payload = {
        'sender_id': 'FSTSMS',
        'message': f"Hello {name}, your counselling session has been successfully booked for {date}.",
        'route': 'v3',
        'numbers': mobile
    }

    headers = {
        'authorization': api_key
    }

    response = requests.post(url, data=payload, headers=headers)
    print(response.text)


def send_booking_confirmation_email(user_email):
    subject = 'Booking Successful'
    message = 'Aapki booking successfully ho gayi hai. Dhanyavaad!'
    email_from = settings.EMAIL_HOST_USER
    recipient_list = [user_email]

    send_mail(subject, message, email_from, recipient_list)



import re

# Crisis keywords for deterministic pre-filtering
CRISIS_KEYWORDS = [
    r"\bsuicide\b", r"\bkill myself\b", r"\bwant to die\b", 
    r"\bharm myself\b", r"\bend my life\b", r"\bself-harm\b", 
    r"\bcutting myself\b", r"\bhang myself\b", r"\bfeeling like dying\b"
]

def check_crisis(text):
    text_lower = text.lower()
    for pattern in CRISIS_KEYWORDS:
        if re.search(pattern, text_lower):
            return True
    return False

def chat_view(request):
    session_uuid = request.session.get('chat_session_uuid')
    chat_messages = []
    if session_uuid:
        chat_session = ChatSession.objects.filter(session_id=session_uuid).first()
        if chat_session:
            chat_messages = ChatMessage.objects.filter(session=chat_session).order_by('created_at')
    
    return render(request, 'chat.html', {'chat_messages': chat_messages})

def clear_chat(request):
    if 'chat_session_uuid' in request.session:
        del request.session['chat_session_uuid']
    return redirect('/chat/')

@csrf_exempt
def chat_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    try:
        data = json.loads(request.body)
        message = data.get("message", "").strip()

        if not message:
            return JsonResponse({"error": "No message provided"}, status=400)

        # 1. Get or create active chat session
        session_uuid = request.session.get('chat_session_uuid')
        chat_session = None
        if session_uuid:
            chat_session = ChatSession.objects.filter(session_id=session_uuid).first()

        if not chat_session:
            profile = None
            if request.user.is_authenticated:
                profile, _ = StudentProfile.objects.get_or_create(user=request.user)
            chat_session = ChatSession.objects.create(profile=profile)
            request.session['chat_session_uuid'] = str(chat_session.session_id)

        # 2. Save user message to database
        ChatMessage.objects.create(
            session=chat_session,
            sender='user',
            message=message
        )

        # 3. SAFETY PRE-FILTER: Crisis detection scan
        if check_crisis(message):
            chat_session.escalated = True
            chat_session.save()
            
            # Fetch counsellor contacts from database
            counsellors = Counsellor.objects.filter(is_available=True)[:3]
            counsellor_info = "\n".join([f"- {c.name} ({c.department}): {c.contact} at {c.campus_location}" for c in counsellors])
            
            crisis_reply = (
                "It sounds like you are going through an incredibly difficult moment, and I want to make sure you are safe. "
                "Please know that you do not have to carry this alone. I strongly encourage you to reach out to a professional "
                "who can support you right now. Here are the contact details of our active campus counsellors:\n\n"
                f"{counsellor_info if counsellor_info else '- Campus Wellness Center: Call +1-800-273-8255'}\n\n"
                "Alternative 24/7 National Helplines:\n"
                "- Suicide & Crisis Lifeline: Call/Text 988 (US) or AASRA: 91-9820466726 (India)\n"
                "Please stay safe. We care about you."
            )
            
            # Save system-override message to database
            ChatMessage.objects.create(
                session=chat_session,
                sender='bot',
                message=crisis_reply
            )
            return JsonResponse({"reply": crisis_reply, "crisis": True})

        # 4. Fetch memory: last 8 messages for context
        history = ChatMessage.objects.filter(session=chat_session).order_by('-created_at')[1:9]
        # Reverse history so it's in chronological order
        history = list(reversed(history))

        # 5. Query the local/cloud AI wrapper
        answer = ask_local_ai(message, history)

        # 6. Save bot message to database
        ChatMessage.objects.create(
            session=chat_session,
            sender='bot',
            message=answer
        )

        return JsonResponse({"reply": answer, "crisis": False})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@user_passes_test(lambda u: u.is_staff)
def forum_delete(request, pk):
    try:
        post = PeerPost.objects.get(pk=pk)
    except PeerPost.DoesNotExist:
        return HttpResponseNotFound("Post not found or already deleted.")
    
    if request.method == 'POST':
        post.delete()
        return redirect('forum-list')
    
    return redirect('forum-list')

def gemini_view(request):
    if request.method == "POST":
        data = json.loads(request.body)
        question = data.get("question")
        answer = ask_local_ai(question)
        return JsonResponse({"answer": answer})