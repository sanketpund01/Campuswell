import os
import google.generativeai as genai
from django.conf import settings

# Configure API key
genai.configure(api_key=settings.GEMINI_API_KEY)

def ask_gemini(question):
    model = genai.GenerativeModel("gemini-1.5-flash")  # or gemini-pro

    response = model.generate_content(question)

    return response.text