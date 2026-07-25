"""
DOCUMENTIQ

Gemini Client

Handles communication with Gemini 2.5 Pro.
"""

from __future__ import annotations

from google import genai
from google.genai import types

from .config import (
    API_KEY,
    MODEL_NAME,
    TEMPERATURE,
    MAX_OUTPUT_TOKENS,
    TIMEOUT,
)


class GeminiClient:

    def __init__(self):

        self.client = genai.Client(
            api_key=API_KEY,
        )

    def generate(
        self,
        prompt: str,
        schema,
    ):

        response = self.client.models.generate_content(

            model=MODEL_NAME,

            contents=prompt,

            config=types.GenerateContentConfig(

                temperature=TEMPERATURE,

                max_output_tokens=MAX_OUTPUT_TOKENS,

                response_mime_type="application/json",

                response_schema=schema,

            ),

        )

        return response.parsed