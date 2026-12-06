
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ProviderResponse:
    """
    Respuesta estandarizada devuelta por cualquier proveedor de LLM.
    """
    content: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class BaseLLMProvider(ABC):
    """
    Interfaz común para todos los proveedores de LLM.
    """

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_message: str
    ) -> ProviderResponse:
        """
        Genera una respuesta utilizando el LLM configurado.
        """
        pass
