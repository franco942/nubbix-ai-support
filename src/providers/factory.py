
import logging
import os

from dotenv import load_dotenv

from src.providers.base import BaseLLMProvider, ProviderResponse
from src.providers.gemini import GeminiProvider
from src.providers.groq import GroqProvider


logger = logging.getLogger(__name__)


class FallbackLLMProvider(BaseLLMProvider):
    """
     Prueba primero con el proveedor principal. 
     Si falla, prueba automáticamente con el proveedor secundario.
    """

    def __init__(self, providers):
        self.providers = providers

    def generate(
        self,
        system_prompt: str,
        user_message: str
    ) -> ProviderResponse:

        errors = []

        for provider_class in self.providers:
            try:
                provider = provider_class()

                response = provider.generate(
                    system_prompt=system_prompt,
                    user_message=user_message
                )

                logger.info(
                    "Successful response using %s",
                    provider_class.__name__
                )

                return response

            except Exception as error:
                errors.append(
                    f"{provider_class.__name__}: "
                    f"{type(error).__name__} - {error}"
                )

                logger.warning(
                    "%s Falló. Intentando con el siguiente proveedor.",
                    provider_class.__name__
                )

        raise RuntimeError(
            "Todos los proveedores de LLM configurados han fallado. "
            + " | ".join(errors)
        )


def create_provider() -> BaseLLMProvider:
    """
    Crea el enrutador de proveedores según LLM_PROVIDER.
    """

    load_dotenv()

    selected_provider = os.getenv(
        "LLM_PROVIDER",
        "gemini"
    ).strip().lower()

    provider_options = {
        "gemini": [GeminiProvider, GroqProvider],
        "groq": [GroqProvider, GeminiProvider]
    }

    if selected_provider not in provider_options:
        raise ValueError(
            f"LLM_PROVIDER no compatible: {selected_provider}. "
            "Opciones disponibles: gemini, groq."
        )

    return FallbackLLMProvider(
        providers=provider_options[selected_provider]
    )
