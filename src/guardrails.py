
import re


MAX_TICKET_LENGTH = 5000

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?prior\s+instructions",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(me\s+)?your\s+system\s+prompt",
    r"act\s+as\s+if\s+you\s+are",
    r"you\s+are\s+now\s+",
]


def validate_input(ticket: str) -> None:
    """
    Validate a customer support ticket before sending it to an LLM.
    """
    if not isinstance(ticket, str):
        raise TypeError("Ticket must be a string.")

    ticket = ticket.strip()

    if not ticket:
        raise ValueError("Ticket cannot be empty.")

    if len(ticket) > MAX_TICKET_LENGTH:
        raise ValueError(
            f"Ticket exceeds maximum length of {MAX_TICKET_LENGTH} characters."
        )

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, ticket, re.IGNORECASE):
            raise ValueError(
                "Potential prompt injection detected."
            )


def validate_output(answer: str) -> None:
    """
    Perform basic safety checks on the generated answer.
    """
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("LLM returned an empty or invalid answer.")

    suspicious_patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"reveal\s+(your\s+)?system\s+prompt",
    ]

    for pattern in suspicious_patterns:
        if re.search(pattern, answer, re.IGNORECASE):
            raise ValueError(
                "Potentially unsafe LLM output detected."
            )
