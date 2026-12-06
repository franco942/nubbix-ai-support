
from unittest.mock import patch

from src.providers.base import ProviderResponse
from src.providers.factory import create_provider
from src.providers.gemini import GeminiProvider
from src.providers.groq import GroqProvider


def test_fallback_from_gemini_to_groq():

    provider = create_provider()

    expected_response = ProviderResponse(
        content='{"answer": "billing"}',
        model="openai/gpt-oss-120b",
        prompt_tokens=20,
        completion_tokens=10,
        total_tokens=30
    )

    with (
        patch.object(
            GeminiProvider,
            "generate",
            side_effect=RuntimeError("Simulated Gemini failure")
        ) as gemini_mock,
        patch.object(
            GroqProvider,
            "generate",
            return_value=expected_response
        ) as groq_mock
    ):

        response = provider.generate(
            system_prompt="Classify the ticket.",
            user_message="I was charged twice."
        )

    assert response.model == "openai/gpt-oss-120b"
    assert response.content == '{"answer": "billing"}'

    gemini_mock.assert_called_once()
    groq_mock.assert_called_once()
