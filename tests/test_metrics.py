
import json

from src import metrics


def test_calculate_cost():
    cost = metrics.calculate_cost(
        prompt_tokens=1000,
        completion_tokens=500,
        input_price_per_million=1.0,
        output_price_per_million=2.0,
    )

    assert cost == 0.002


def test_record_metrics(tmp_path, monkeypatch):
    test_file = tmp_path / "metrics.jsonl"

    monkeypatch.setattr(metrics, "METRICS_FILE", test_file)

    metrics.record_metrics(
        model="test-model",
        prompt_tokens=100,
        completion_tokens=50,
        total_tokens=150,
        latency_ms=1200,
        cost_usd=0.001,
    )

    records = test_file.read_text(encoding="utf-8").splitlines()
    record = json.loads(records[0])

    assert record["model"] == "test-model"
    assert record["total_tokens"] == 150
    assert record["latency_ms"] == 1200
    assert record["cost_usd"] == 0.001
