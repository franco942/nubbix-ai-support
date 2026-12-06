
from src.prompt_loader import load_prompt


def test_load_zero_shot_prompt():
    prompt = load_prompt("v1_zero_shot.yaml")

    assert prompt["name"] == "nubbix_zero_shot"
    assert prompt["version"] == "1.0"
    assert "system_prompt" in prompt


def test_load_few_shot_prompt():
    prompt = load_prompt("v2_few_shot.yaml")

    assert prompt["name"] == "nubbix_few_shot"
    assert prompt["version"] == "2.0"
    assert "Few-shot examples" in prompt["system_prompt"]
