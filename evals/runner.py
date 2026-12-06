import json
import os
import time
from pathlib import Path
from typing import Dict, List
from dotenv import load_dotenv

from src.schemas import CATEGORIES
from src.services.triage_service import triage_ticket

load_dotenv()

DATASET_PATH = Path("evals/dataset.jsonl")
RESULTS_PATH = Path("data/eval_results.json")
PROMPT_VERSIONS = ["v1_zero_shot.yaml", "v2_few_shot.yaml"]


def main() -> None:
    """Orquesta la lectura del dataset JSONL, evaluación de prompts y reporte final."""
    dataset = load_dataset(DATASET_PATH)

    summary = [evaluate_prompt(version, dataset) for version in PROMPT_VERSIONS]

    save_results(summary, RESULTS_PATH)
    print_summary_table(summary)


def load_dataset(path: Path) -> List[dict]:
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el dataset en {path}")
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def evaluate_prompt(prompt_version: str, dataset: List[dict]) -> dict:
    """Evalúa el dataset completo contra una versión específica de prompt."""
    os.environ["PROMPT_VERSION"] = prompt_version

    y_true: List[str] = []
    y_pred: List[str] = []
    errors: List[dict] = []
    latencies: List[float] = []

    print(f"\nEvaluando {prompt_version} ({len(dataset)} tickets)...")

    for item in dataset:
        ticket_id = item["id"]
        text = item["text"]
        expected = item["expected_category"]

        start = time.perf_counter()
        try:
            result = triage_ticket(text)
            predicted = result.category.value
        except Exception as exc:
            predicted = "error"
            errors.append({"id": ticket_id, "error": str(exc)})

        elapsed_ms = (time.perf_counter() - start) * 1000
        latencies.append(elapsed_ms)

        y_true.append(expected)
        y_pred.append(predicted)

        if predicted != expected:
            errors.append({
                "id": ticket_id,
                "text": text,
                "expected": expected,
                "predicted": predicted,
                "is_ambiguous": item.get("is_ambiguous", False),
            })

    metrics = compute_classification_metrics(y_true, y_pred, CATEGORIES)
    avg_latency = round(sum(latencies) / len(latencies), 2) if latencies else 0.0

    return {
        "prompt_version": prompt_version,
        "provider": os.getenv("LLM_PROVIDER", "gemini"),
        "metrics": metrics,
        "avg_latency_ms": avg_latency,
        "total_errors": len(errors),
        "misclassified": errors,
    }


def compute_classification_metrics(y_true: List[str], y_pred: List[str], labels: List[str]) -> Dict:
    """Calcula Score Global (Macro) y Score por Categoría usando CATEGORIES de schemas.py."""
    total = len(y_true)
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / total if total > 0 else 0.0

    precisions, recalls, f1s = [], [], []
    per_category: Dict[str, Dict[str, float]] = {}

    for label in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        precisions.append(precision)
        recalls.append(recall)
        f1s.append(f1)

        per_category[label] = {
            "precision": round(precision * 100, 2),
            "recall": round(recall * 100, 2),
            "f1_score": round(f1 * 100, 2),
        }

    return {
        "global": {
            "accuracy": round(accuracy * 100, 2),
            "precision": round((sum(precisions) / len(labels)) * 100, 2),
            "recall": round((sum(recalls) / len(labels)) * 100, 2),
            "f1_score": round((sum(f1s) / len(labels)) * 100, 2),
        },
        "per_category": per_category,
    }


def save_results(summary: List[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


def print_summary_table(summary: List[dict]) -> None:
    print("\n" + "=" * 72)
    print(" SCORE GLOBAL")
    print("=" * 72)
    print(f"{'Prompt Version':<22} | {'Accuracy':<9} | {'Precision':<9} | {'Recall':<8} | {'F1-Score':<8}")
    print("-" * 72)
    for row in summary:
        g = row["metrics"]["global"]
        print(
            f"{row['prompt_version']:<22} | "
            f"{g['accuracy']:>7}% | "
            f"{g['precision']:>8}% | "
            f"{g['recall']:>7}% | "
            f"{g['f1_score']:>7}%"
        )

    print("\n" + "=" * 72)
    print(" SCORE POR CATEGORÍA")
    print("=" * 72)
    for row in summary:
        print(f"\n> {row['prompt_version']}:")
        for cat, vals in row["metrics"]["per_category"].items():
            print(f"  - {cat:<10}: Precision={vals['precision']:>6}% | Recall={vals['recall']:>6}% | F1={vals['f1_score']:>6}%")
    print("=" * 72)
    print(f"Reporte detallado guardado en: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
