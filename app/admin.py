from django.contrib import admin
from .models import Booking, PeerPost, Resource, ChatSession, ChatMessage   # your models here

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'date', 'time', 'email_verified', 'created_at')
    list_filter = ('email_verified', 'date')
    search_fields = ('name', 'email')
admin.site.register(PeerPost)
admin.site.register(Resource)
admin.site.register(ChatSession)
admin.site.register(ChatMessage)