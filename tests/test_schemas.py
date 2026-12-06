
import pytest
from pydantic import ValidationError

from src.schemas import TriageResponse


# Respuesta base válida
def valid_response():
    return {
        "answer": "El cliente tiene un inconveniente de facturación.",
        "confidence": 0.95,
        "category": "billing",
        "actions": [
            {
                "action": "Verificar el último comprobante.",
                "priority": "high"
            }
        ]
    }


def test_invalid_category():
    data = valid_response()
    data["category"] = "marketing"

    with pytest.raises(ValidationError):
        TriageResponse.model_validate(data)


def test_invalid_priority():
    data = valid_response()
    data["actions"][0]["priority"] = "urgent"

    with pytest.raises(ValidationError):
        TriageResponse.model_validate(data)


def test_invalid_confidence():
    data = valid_response()
    data["confidence"] = 1.5

    with pytest.raises(ValidationError):
        TriageResponse.model_validate(data)
