
import json
import os
import time

from dotenv import load_dotenv
from pydantic import ValidationError

from src.guardrails import validate_input, validate_output
from src.metrics import record_metrics
from src.prompt_loader import load_prompt
from src.providers.factory import create_provider
from src.schemas import TriageResponse


MAX_RETRIES = 1


def triage_ticket(ticket: str) -> TriageResponse:
    """
    Analyze a customer support ticket and return a validated response.
    """

    load_dotenv()

    # 1. Validate input
    validate_input(ticket)

    # 2. Load the configured prompt
    prompt_version = os.getenv(
        "PROMPT_VERSION",
        "v1_zero_shot.yaml"
    )

    prompt_data = load_prompt(prompt_version)
    system_prompt = prompt_data["system_prompt"]

    # 3. Create the configured LLM provider
    provider = create_provider()

    # 4. Generate and validate the response
    for attempt in range(MAX_RETRIES + 1):

        current_prompt = system_prompt

        if attempt > 0:
            current_prompt += """

            IMPORTANT:
            Your previous response did not satisfy the required schema.
            Analyze the ticket again and return a valid JSON object
            following the exact response format.
            """

        start_time = time.perf_counter()

        response = provider.generate(
            system_prompt=current_prompt,
            user_message=ticket
        )

        latency_ms = (time.perf_counter() - start_time) * 1000

        # 5. Record execution metrics
        record_metrics(
            model=response.model,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            total_tokens=response.total_tokens,
            latency_ms=latency_ms,
            cost_usd=None
        )

        try:
            # 6. Parse and validate JSON with Pydantic
            result = TriageResponse.model_validate_json(
                response.content
            )

            # 7. Apply output guardrails
            validate_output(result.answer)

            return result

        except (ValidationError, ValueError, json.JSONDecodeError):
            if attempt == MAX_RETRIES:
                raise ValueError(
                    "The LLM failed to return a valid response "
                    "after the maximum number of retries."
                )

    raise RuntimeError("Unexpected error during ticket classification.")
