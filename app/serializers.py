from rest_framework import serializers
from .models import ChatMessage, ChatSession, Resource, Appointment, ScreeningResult, PeerPost

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta: model = ChatMessage; fields = '__all__'

class ChatSessionSerializer(serializers.ModelSerializer):
    class Meta: model = ChatSession; fields = '__all__'

class ResourceSerializer(serializers.ModelSerializer):
    class Meta: model = Resource; fields = '__all__'
