"""Severity Assessment (SK-006) and Public Safety Assessment (SK-011) Skills (TASK-038)."""

from __future__ import annotations

from typing import Any

_BASE_SCORES: dict[str, int] = {
    "ROAD_BRIDGE_DAMAGE": 75,
    "ROAD_FLOODING": 60,
    "ROAD_SURFACE_DAMAGE": 50,
    "ROAD_DRAINAGE_BLOCKED": 45,
    "ROAD_POTHOLE": 40,
    "ROAD_SIGN_DAMAGE": 35,
    "ROAD_CRACK": 25,
}


def assess_severity(
    *,
    sub_category_code: str,
    road_class: str = "UNKNOWN",
    lane_blocked: bool = False,
    near_school_or_hospital: bool = False,
) -> dict[str, Any]:
    """SK-006: Objective rubric-based severity scoring (immune to vote counts)."""
    score = _BASE_SCORES.get(sub_category_code, 35)
    factors: list[str] = [f"base:{sub_category_code}"]

    if road_class in ("E", "A", "B"):
        score += 15
        factors.append(f"arterial_road:{road_class}")
    if lane_blocked:
        score += 15
        factors.append("lane_blocked")
    if near_school_or_hospital:
        score += 15
        factors.append("sensitive_poi_proximity")

    clamped = max(1, min(100, score))
    if clamped >= 80:
        level = "CRITICAL"
    elif clamped >= 60:
        level = "HIGH"
    elif clamped >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "severity": level,
        "score": clamped,
        "factors": factors,
        "safety_critical": clamped >= 80,
    }


def assess_public_safety(
    *,
    sub_category_code: str,
    normalized_text: str,
    lane_blocked: bool = False,
) -> dict[str, Any]:
    """SK-011: Detect immediate life-safety hazards and draft HITL warning."""
    lower = normalized_text.lower()
    critical_cue = (
        sub_category_code == "ROAD_BRIDGE_DAMAGE"
        or "collapsed" in lower
        or "live wire" in lower
        or "washed out" in lower
    )
    if not (critical_cue or (sub_category_code == "ROAD_FLOODING" and lane_blocked)):
        return {"immediate_hazard": False, "hazard_type": None, "status": "NONE"}

    return {
        "immediate_hazard": True,
        "hazard_type": sub_category_code,
        "status": "PENDING_APPROVAL",
        "recommended_warning_text": {
            "en": "Safety Advisory: Severe road hazard reported ahead. Use caution.",
            "si": "ආරක්ෂිත නිවේදනය: ඉදිරියෙන් දැඩි මාර්ග අවදානමක් ඇත. ප්‍රවේශමෙන් ගමන් කරන්න.",
            "ta": "பாதுகாப்பு எச்சரிக்கை: முன்னால் கடுமையான சாலை ஆபத்து உள்ளது. கவனமாக செல்லவும்.",
        },
    }
