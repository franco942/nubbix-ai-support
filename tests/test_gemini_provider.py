
from src.providers.gemini import GeminiProvider


def test_gemini_connection():
    provider = GeminiProvider()

    response = provider.generate(
        system_prompt=(
            "You are a support ticket classifier. "
            "Return only a valid JSON object with one field: answer."
        ),
        user_message="I was charged twice for my subscription."
    )

    print("\nGemini response:", response.content)
    print("Model:", response.model)
    print("Prompt tokens:", response.prompt_tokens)
    print("Completion tokens:", response.completion_tokens)
    print("Total tokens:", response.total_tokens)

    assert response.content
    assert response.model
    assert response.total_tokens > 0


