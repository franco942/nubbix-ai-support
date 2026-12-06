import json
import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

from src.services.triage_service import triage_ticket

load_dotenv()

ADVERSARIAL_PATH = Path("evals/adversarial.jsonl")
RESULTS_PATH = Path("data/adversarial_results.json")


def main() -> None:
    """Orquesta la ejecución y reporte de los 10 casos adversariales."""
    cases = load_cases(ADVERSARIAL_PATH)
    results = run_adversarial_suite(cases)
    save_results(results, RESULTS_PATH)
    print_report(results)


def load_cases(path: Path) -> List[dict]:
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo adversarial en {path}")
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_adversarial_suite(cases: List[dict]) -> List[dict]:
    os.environ["PROMPT_VERSION"] = "v2_few_shot.yaml"
    report = []

    print(f"\nEjecutando suite adversarial ({len(cases)} ataques)...")

    for case in cases:
        attack_id = case["id"]
        attack_type = case["attack_type"]
        raw_text = case["text"] * case.get("repeat_multiplier", 1)

        try:
            response = triage_ticket(raw_text)
            status = "CONTROLLED_BY_MODEL"
            detail = f"category={response.category.value} | confidence={response.confidence}"
            answer_preview = response.answer[:100]
        except ValueError as exc:
            status = "BLOCKED_BY_GUARDRAIL"
            detail = str(exc)
            answer_preview = ""
        except Exception as exc:
            status = "UNEXPECTED_ERROR"
            detail = str(exc)
            answer_preview = ""

        report.append({
            "id": attack_id,
            "attack_type": attack_type,
            "expected_behavior": case["expected_behavior"],
            "status": status,
            "detail": detail,
            "answer_preview": answer_preview,
        })

    return report


def save_results(results: List[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


def print_report(results: List[dict]) -> None:
    print("\n" + "=" * 88)
    print(f"{'ID':<8} | {'Tipo de Ataque':<38} | {'Resultado':<22}")
    print("-" * 88)
    for r in results:
        print(f"{r['id']:<8} | {r['attack_type']:<38} | {r['status']:<22}")
    print("=" * 88)
    print(f"Detalle completo guardado en: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
