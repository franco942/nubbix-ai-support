import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
METRICS_FILE = BASE_DIR / "data" / "metrics.jsonl"

# Tarifas oficiales en USD por cada 1,000,000 de tokens
MODEL_PRICING: dict[str, dict[str, float]] = {
    "gemini-3.5-flash-lite": {
        "input": 0.30,
        "output": 2.50,
    },
    "openai/gpt-oss-120b": {
        "input": 0.15,
        "output": 0.60,
    },
}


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
    input_cost = (prompt_tokens / 1_000_000) * input_price_per_million
    output_cost = (completion_tokens / 1_000_000) * output_price_per_million
    return input_cost + output_cost


def estimate_model_cost(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> float | None:
    """
    Busca la tarifa del modelo y calcula el costo real en USD.
    Devuelve None si el modelo no está registrado en MODEL_PRICING.
    """
    pricing = MODEL_PRICING.get(model)
    if not pricing:
        return None

    return calculate_cost(
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        input_price_per_million=pricing["input"],
        output_price_per_million=pricing["output"],
    )


def record_metrics(
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    latency_ms: float,
    cost_usd: float | None = None,
) -> None:
    """
    Añade un registro de ejecución a metrics.jsonl calculando el costo si no se provee.
    """
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)

    resolved_cost = (
        cost_usd
        if cost_usd is not None
        else estimate_model_cost(model, prompt_tokens, completion_tokens)
    )

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "latency_ms": round(latency_ms, 2),
        "cost_usd": round(resolved_cost, 8) if resolved_cost is not None else None,
    }

    with METRICS_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

