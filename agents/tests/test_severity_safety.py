"""Unit tests for SK-006 Severity & SK-011 Public Safety Skills (TASK-038, TC-027)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from agents.skills.severity_safety import assess_public_safety, assess_severity  # noqa: E402


def test_severity_rubric_and_public_safety_hitl_draft() -> None:
    """Verify SK-006 rubric scoring and SK-011 PENDING_APPROVAL warning draft (TC-027)."""
    sev = assess_severity(
        sub_category_code="ROAD_BRIDGE_DAMAGE",
        road_class="B",
        lane_blocked=True,
        near_school_or_hospital=True,
    )
    assert sev["severity"] == "CRITICAL"
    assert sev["score"] == 100
    assert sev["safety_critical"] is True

    warn = assess_public_safety(
        sub_category_code="ROAD_BRIDGE_DAMAGE",
        normalized_text="Bridge approach washed out",
        lane_blocked=True,
    )
    assert warn["immediate_hazard"] is True
    assert warn["status"] == "PENDING_APPROVAL"
    assert set(warn["recommended_warning_text"].keys()) == {"en", "si", "ta"}
