
from pathlib import Path

import yaml


BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"


def load_prompt(version: str) -> dict:
    """
    Load a versioned prompt from the prompts directory.

    Args:
        version: Prompt filename, for example v1_zero_shot.yaml.

    Returns:
        Dictionary containing prompt metadata and system instructions.
    """
    prompt_path = PROMPTS_DIR / version

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    with prompt_path.open("r", encoding="utf-8") as file:
        prompt_data = yaml.safe_load(file)

    if not isinstance(prompt_data, dict):
        raise ValueError("Invalid prompt file format.")

    required_fields = ["name", "version", "system_prompt"]

    for field in required_fields:
        if field not in prompt_data:
            raise ValueError(
                f"Missing required field in prompt: {field}"
            )

    return prompt_data

