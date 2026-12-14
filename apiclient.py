"""Gemini chat client used by the web API."""

import os
from typing import Iterable, TypedDict

from google import genai

from dotenv import load_dotenv

load_dotenv()

#MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

system_prompts="""You are a patient math tutor. 
Do not directly answer a student's questions. 
Guide them to a solution step by step."""
class ChatMessage(TypedDict):
    role: str
    content: str


def get_ai_response(messages: Iterable[ChatMessage]) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in the environment or .env file.")

    client = genai.Client(api_key=api_key)
    contents = [
        {
            "role": "model" if message["role"] == "assistant" else "user",
            "parts": [{"text": message["content"]}],
        }
        for message in messages
    ]
    response = client.models.generate_content(
        model=MODEL,
        contents=contents,
      
        config={"max_output_tokens": 700,"system_instruction":system_prompts,"temperature": 0.3},
    )
    answer = response.text
    if not answer:
        raise RuntimeError("Gemini returned an empty response.")
    return answer.strip()
