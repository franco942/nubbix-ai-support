
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.providers.base import BaseLLMProvider, ProviderResponse


class GeminiProvider(BaseLLMProvider):
    """
    Gemini implementation of the common LLM provider interface.
    """

    def __init__(self):
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing from environment variables."
            )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        self.client = genai.Client(api_key=api_key)

    def generate(
        self,
        system_prompt: str,
        user_message: str
    ) -> ProviderResponse:

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                temperature=0.2
            )
        )

        content = response.text

        if not content:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        usage = response.usage_metadata

        prompt_tokens = (
            usage.prompt_token_count if usage else 0
        )

        completion_tokens = (
            usage.candidates_token_count if usage else 0
        )

        total_tokens = (
            usage.total_token_count if usage else 0
        )

        return ProviderResponse(
            content=content,
            model=self.model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens
        )
