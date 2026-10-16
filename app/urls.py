from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('resources/', views.resources_list, name='resources'),
    path('resources/<int:pk>/', views.resource_detail, name='resource-detail'),
    path('booking/', views.booking, name='booking'),
    path('booking-success/', views.booking_success, name='booking_success'),
    path('booking/verify/<int:booking_id>/', views.booking_verify, name='booking_verify'),
    path('booking/resend/<int:booking_id>/', views.booking_resend, name='booking_resend'),
    path('forum/', views.forum_list, name='forum-list'),
    path('forum/create/', views.forum_create, name='forum-create'),
    path('forum/<int:pk>/', views.forum_detail, name='forum-detail'),
    path('api/chat/send/', views.chat_send, name='chat-send'),
    path('api/chat/history/<uuid:session_id>/', views.chat_history, name='chat-history'),
    path('chat/', views.chat_view, name='chat-send'),
    path('chat/api/', views.chat_api, name='chat-api'),
    path('chat/clear/', views.clear_chat, name='clear-chat'),
    path('forum/delete/<int:pk>/', views.forum_delete, name='forum-delete'),
]
