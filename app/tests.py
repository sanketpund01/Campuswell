from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from .models import ChatSession, ChatMessage, Counsellor
import json

class ChatBotTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # Seed test data for counsellors
        self.counsellor = Counsellor.objects.create(
            name="Dr. Smith",
            department="Mental Health & Counselling",
            contact="+91-12345-67890",
            campus_location="Block A, Room 102",
            is_available=True
        )

    def test_crisis_keyword_interception(self):
        """
        Verify that crisis keywords are intercepted by the pre-filter,
        the session is flagged as escalated, and counsellor details are returned.
        """
        payload = {"message": "I feel so hopeless and want to kill myself today."}
        response = self.client.post(
            "/chat/api/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        # Check HTTP status
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        
        # Verify response structure and crisis flag
        self.assertTrue(data.get("crisis"))
        self.assertIn("counsellors", data.get("reply").lower() or "")
        self.assertIn("Dr. Smith", data.get("reply"))
        self.assertIn("+91-12345-67890", data.get("reply"))

        # Verify database state
        session_uuid = self.client.session.get('chat_session_uuid')
        self.assertIsNotNone(session_uuid)
        
        chat_session = ChatSession.objects.get(session_id=session_uuid)
        self.assertTrue(chat_session.escalated)
        
        messages = ChatMessage.objects.filter(session=chat_session)
        # Should have 2 messages: 1 from user, 1 from bot (safety response)
        self.assertEqual(messages.count(), 2)
        self.assertEqual(messages[0].sender, 'user')
        self.assertEqual(messages[1].sender, 'bot')
        self.assertEqual(messages[1].message, data.get("reply"))

    @patch('app.views.ask_local_ai')
    def test_standard_message_flow(self, mock_ask_ai):
        """
        Verify that non-crisis messages bypass the crisis filter,
        call the AI wrapper, and return the AI response.
        """
        mock_response = "I hear you, and it's completely normal to feel stressed before exams. Let's make a plan together."
        mock_ask_ai.return_value = mock_response

        payload = {"message": "I have exam stress, help me."}
        response = self.client.post(
            "/chat/api/",
            data=json.dumps(payload),
            content_type="application/json"
        )
        
        # Check HTTP status
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        
        # Verify reply
        self.assertFalse(data.get("crisis"))
        self.assertEqual(data.get("reply"), mock_response)
        
        # Verify AI function was called with current prompt
        mock_ask_ai.assert_called_once()
        
        # Verify database state
        session_uuid = self.client.session.get('chat_session_uuid')
        chat_session = ChatSession.objects.get(session_id=session_uuid)
        self.assertFalse(chat_session.escalated)
        
        messages = ChatMessage.objects.filter(session=chat_session)
        self.assertEqual(messages.count(), 2)
        self.assertEqual(messages[0].sender, 'user')
        self.assertEqual(messages[1].sender, 'bot')
        self.assertEqual(messages[1].message, mock_response)
