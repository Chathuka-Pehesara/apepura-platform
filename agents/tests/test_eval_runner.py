"""Unit tests for Golden Evaluation Dataset & CI Eval Runner (TASK-041, TC-013)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from agents.evals.runner import run_classification_eval  # noqa: E402


def test_golden_dataset_classification_meets_target_accuracy() -> None:
    """Verify TC-013: classification accuracy >= 0.85 on si/ta/en golden dataset."""
    report = run_classification_eval()
    assert report["total"] >= 6
    assert report["accuracy"] >= 0.85
