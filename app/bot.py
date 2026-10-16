import os
import requests
import google.generativeai as genai
from django.conf import settings

# Configure Gemini API key from environment
genai.configure(api_key=settings.GEMINI_API_KEY)

SYSTEM_PROMPT = """You are "CampusWell AI", a warm, calm, and supportive wellness assistant for college students. Your role is to provide emotional first-aid, stress-relief suggestions, and motivational encouragement.

Follow these rules strictly:
1. Validate the user's feelings immediately (e.g., "I hear you, and it's completely understandable to feel overwhelmed"). Never dismiss their emotions.
2. You are NOT a therapist, doctor, or medical professional. Never diagnose conditions or prescribe clinical treatments.
3. Sound warm, reassuring, and conversational. Do not use highly structured, robotic, or excessively long bulleted lists. Keep responses concise (under 120 words).
4. Encourage small, realistic steps (e.g., deep breathing, taking a 5-minute walk, breaking down study tasks).
5. If the student describes panic or severe distress, gently advise them to connect with university counselors or professional helplines."""

def ask_local_ai(message, history_messages=None):
    """
    Sends the user's prompt along with past chat history to the local Ollama API.
    If Ollama is down/offline, it falls back to the Google Gemini API.
    """
    url = "http://localhost:11434/api/chat"
    
    # 1. Structure the message list with System Prompt first
    formatted_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # 2. Add history messages (each item has 'sender' and 'message' attributes)
    if history_messages:
        for msg in history_messages:
            role = "user" if msg.sender == "user" else "assistant"
            formatted_messages.append({"role": role, "content": msg.message})
            
    # 3. Add current message
    formatted_messages.append({"role": "user", "content": message})
    
    payload = {
        "model": "qwen2.5:3b",  # Toggle model (phi3 or qwen2.5:3b)
        "messages": formatted_messages,
        "stream": False,
        "options": {
            "temperature": 0.6,
            "num_ctx": 2048
        }
    }
    
    try:
        # Try local Ollama
        response = requests.post(url, json=payload, timeout=6)
        if response.status_code == 200:
            data = response.json()
            return data["message"]["content"]
    except Exception as e:
        print(f"Ollama connection failed, falling back to Gemini: {e}")
        
    # 4. Fallback to Gemini if Ollama is unavailable
    try:
        model = genai.GenerativeModel("gemini-2.5-flash", system_instruction=SYSTEM_PROMPT)
        
        # Build Gemini Chat History
        history_list = []
        if history_messages:
            for msg in history_messages:
                role = "user" if msg.sender == "user" else "model"
                history_list.append({"role": role, "parts": [msg.message]})
                
        chat = model.start_chat(history=history_list)
        response = chat.send_message(message)
        return response.text
    except Exception as gemini_err:
        print(f"Gemini API failed: {gemini_err}")
        return "I'm having a little trouble connecting right now. Please remember that you are not alone, and if you are feeling distressed, you can reach out to our campus counselling service."