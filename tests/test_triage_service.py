
from unittest.mock import patch

import pytest

from src.providers.base import ProviderResponse
from src.schemas import TriageResponse
from src.services.triage_service import triage_ticket


VALID_JSON = """
{
    "answer": "The customer reports a duplicate subscription charge.",
    "confidence": 0.98,
    "category": "billing",
    "actions": [
        {
            "action": "Verify the latest payment transactions.",
            "priority": "high"
        }
    ]
}
"""


def test_triage_ticket_success():
    fake_response = ProviderResponse(
        content=VALID_JSON,
        model="test-model",
        prompt_tokens=100,
        completion_tokens=50,
        total_tokens=150
    )

    with (
        patch(
            "src.services.triage_service.load_prompt",
            return_value={
                "name": "test",
                "version": "1.0",
                "system_prompt": "Classify the ticket."
            }
        ),
        patch(
            "src.services.triage_service.create_provider"
        ) as provider_factory,
        patch(
            "src.services.triage_service.record_metrics"
        ) as metrics_mock
    ):
        provider_factory.return_value.generate.return_value = fake_response

        result = triage_ticket(
            "I was charged twice for my subscription."
        )

    assert isinstance(result, TriageResponse)
    assert result.category.value == "billing"
    assert result.confidence == 0.98
    metrics_mock.assert_called_once()


def test_triage_ticket_retries_invalid_response():
    valid_response = ProviderResponse(
        content=VALID_JSON,
        model="test-model",
        prompt_tokens=100,
        completion_tokens=50,
        total_tokens=150
    )

    invalid_response = ProviderResponse(
        content='{"answer": "Invalid response"}',
        model="test-model",
        prompt_tokens=100,
        completion_tokens=20,
        total_tokens=120
    )

    with (
        patch(
            "src.services.triage_service.load_prompt",
            return_value={
                "name": "test",
                "version": "1.0",
                "system_prompt": "Classify the ticket."
            }
        ),
        patch(
            "src.services.triage_service.create_provider"
        ) as provider_factory,
        patch(
            "src.services.triage_service.record_metrics"
        )
    ):
        provider = provider_factory.return_value

        provider.generate.side_effect = [
            invalid_response,
            valid_response
        ]

        result = triage_ticket(
            "I was charged twice for my subscription."
        )

    assert result.category.value == "billing"
    assert provider.generate.call_count == 2


def test_triage_ticket_rejects_empty_input():
    with pytest.raises(ValueError):
        triage_ticket("   ")

