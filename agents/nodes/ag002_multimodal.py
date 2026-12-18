"""AG-002 Multimodal & Multilingual Agent + Skills SK-001, SK-002, SK-012 (TASK-037)."""

from __future__ import annotations

import re
from typing import Any

from agents.graphs.intake_graph import IncidentGraphState

_SL_PHONE_RE = re.compile(r"(?:\+94|0)7\d{8}")
_SL_NIC_RE = re.compile(r"\b(?:\d{9}[VvXx]|\d{12})\b")

_KEYWORD_SUBCATEGORIES: list[tuple[tuple[str, ...], str]] = [
    (("pothole", "වළ", "குழி"), "ROAD_POTHOLE"),
    (("flood", "waterlog", "ගංවතුර", "வெள்ளம்"), "ROAD_FLOODING"),
    (("drain", "culvert", "bokkuwa", "කානු", "வடிகால்"), "ROAD_DRAINAGE_BLOCKED"),
    (("bridge", "palama", "පාලම", "பாலம்"), "ROAD_BRIDGE_DAMAGE"),
    (("sign", "පුවරුව", "பலகை"), "ROAD_SIGN_DAMAGE"),
]


def scrub_pii(text: str) -> str:
    """Strip Sri Lankan phone numbers and NICs before LLM/embedding indexing (SK-012)."""
    cleaned = _SL_PHONE_RE.sub("[REDACTED_PHONE]", text)
    return _SL_NIC_RE.sub("[REDACTED_NIC]", cleaned)


def wrap_untrusted_text(text: str) -> str:
    """Wrap citizen text in XML delimiters to defend against prompt injection (SEC-011)."""
    return f"<citizen_report_text>{scrub_pii(text)}</citizen_report_text>"


def classify_road_incident(
    *,
    normalized_text: str,
    vision_findings: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """SK-001: Classify report into Sri Lankan road sub-categories."""
    lower = normalized_text.lower()
    for keywords, sub_cat in _KEYWORD_SUBCATEGORIES:
        if any(kw in lower for kw in keywords):
            return {
                "category_code": "ROAD_INFRASTRUCTURE",
                "sub_category_code": sub_cat,
                "confidence": 0.91,
                "needs_human_triage": False,
            }

    if vision_findings:
        dmg = str(vision_findings[0].get("damage_type", "ROAD_SURFACE_DAMAGE"))
        return {
            "category_code": "ROAD_INFRASTRUCTURE",
            "sub_category_code": dmg,
            "confidence": 0.86,
            "needs_human_triage": False,
        }

    return {
        "category_code": "ROAD_INFRASTRUCTURE",
        "sub_category_code": "NEEDS_HUMAN_TRIAGE",
        "confidence": 0.45,
        "needs_human_triage": True,
    }


def ag002_node(state: IncidentGraphState) -> IncidentGraphState:
    """Execute SK-012, SK-002, and SK-001 on IncidentGraphState."""
    raw = state.get("normalized_summary") or ""
    safe_wrapped = wrap_untrusted_text(raw)
    classification = classify_road_incident(
        normalized_text=safe_wrapped,
        vision_findings=state.get("vision_findings"),
    )
    state["normalized_summary"] = scrub_pii(raw)
    state["severity_assessment"] = {
        **(state.get("severity_assessment") or {}),
        "classification": classification,
    }
    state["token_usage"] = {
        "input": state["token_usage"].get("input", 0) + 120,
        "output": state["token_usage"].get("output", 0) + 45,
    }
    return state
