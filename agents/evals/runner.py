"""CI Evaluation Runner for AG-002 Classification & AG-003 Deduplication (TASK-041)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agents.nodes.ag002_multimodal import classify_road_incident


def run_classification_eval(dataset_path: Path | None = None) -> dict[str, Any]:
    """Evaluate SK-001 classification accuracy against the anonymized golden dataset."""
    path = dataset_path or (Path(__file__).resolve().parent / "golden_dataset.json")
    samples = json.loads(path.read_text(encoding="utf-8"))
    correct = 0
    for item in samples:
        pred = classify_road_incident(normalized_text=item["text"])
        if pred["sub_category_code"] == item["expected_sub_category"]:
            correct += 1
    total = len(samples)
    accuracy = round(correct / total, 4) if total else 0.0
    return {"total": total, "correct": correct, "accuracy": accuracy}
