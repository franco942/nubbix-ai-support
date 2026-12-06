
from src.providers.groq import GroqProvider


def test_groq_connection():
    provider = GroqProvider()

    response = provider.generate(
        system_prompt=(
            "You are a support ticket classifier. "
            "Return only a valid JSON object with one field: answer."
        ),
        user_message="I was charged twice for my subscription."
    )

    print("\nGroq response:", response.content)
    print("Model:", response.model)
    print("Prompt tokens:", response.prompt_tokens)
    print("Completion tokens:", response.completion_tokens)
    print("Total tokens:", response.total_tokens)

    assert response.content
    assert response.model
    assert response.total_tokens > 0
