#this is LLM service file which will be used to call the LLM API 
# and get the response from the LLM API. This file will be used in the backend/app/services/llm.py file.



import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Locate backend directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from backend/.env
load_dotenv(BASE_DIR / ".env")


class GeminiLLMService:

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = "gemini-3.5-flash-lite"
        self.client = None

    def get_client(self):
        """
        Create Gemini client when needed.
        """

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. Check backend/.env"
            )

        if self.client is None:
            self.client = genai.Client(
                api_key=self.api_key
            )

        return self.client

    def generate_response(
        self,
        question: str,
        context: str = "",
        system_prompt: str = ""
    ):
        """
        Generate an AI response using Gemini.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not context or not context.strip():
            return (
                "I could not find sufficient information "
                "in the uploaded documents."
            )

        if not system_prompt:
            system_prompt = (
                "Answer using only the provided document context. "
                "Do not invent facts. If the answer is not supported, "
                "say that sufficient information was not found."
            )

        user_prompt = f"""
DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

Answer using only the document context.
"""

        client = self.get_client()

        response = client.models.generate_content(
            model=self.model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.2
            )
        )

        answer = response.text

        if not answer:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return answer.strip()


# Create reusable service
gemini_service = GeminiLLMService()
