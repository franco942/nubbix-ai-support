
import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
METRICS_FILE = BASE_DIR / "data" / "metrics.jsonl"


def calculate_cost(
    prompt_tokens: int,
    completion_tokens: int,
    input_price_per_million: float,
    output_price_per_million: float,
) -> float:
    """
    Calculate estimated LLM cost in USD.
    Prices are expressed in USD per million tokens.
    """
    input_cost = (
        prompt_tokens / 1_000_000
    ) * input_price_per_million

    output_cost = (
        completion_tokens / 1_000_000
    ) * output_price_per_million

    return input_cost + output_cost


def record_metrics(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    latency_ms: float,
    cost_usd: float | None,
) -> None:
    """
    Añade un registro de ejecución a metrics.jsonl.
    """
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "latency_ms": round(latency_ms, 2),
        "cost_usd": round(cost_usd, 8) if cost_usd is not None else None,
    }

    with METRICS_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")
