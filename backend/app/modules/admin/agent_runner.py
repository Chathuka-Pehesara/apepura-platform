"""Live report triage runner invoking AG-002, SK-006, SK-011, and AG-004 (SK-005)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = str(Path(__file__).resolve().parents[4])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from agents.llm_client import classify_with_llm, resolve_llm_config  # noqa: E402
from agents.nodes.ag002_multimodal import classify_road_incident, scrub_pii  # noqa: E402
from agents.nodes.ag004_authority import identify_authority  # noqa: E402
from agents.skills.severity_safety import assess_public_safety, assess_severity  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.modules.admin.agents import AgentOpsService, get_agent_ops_service  # noqa: E402


def run_live_triage(
    *,
    raw_text: str,
    road_class: str = "R",
    ops_service: AgentOpsService | None = None,
) -> dict[str, Any]:
    """Run enabled agents on a submitted report; returns structured incident triage fields."""
    ops = ops_service or get_agent_ops_service()
    cleaned_text = scrub_pii(raw_text)
    lower = cleaned_text.lower()
    lane_blocked = any(
        cue in lower
        for cue in ("cannot go", "cannot pass", "blocked road", "impassable", "closed", "blocking")
    )

    sub_category: str | None = None
    severity = "MEDIUM"
    severity_score = 50
    reliability_score = 50
    is_triaged = False
    safety_advisory: dict[str, Any] | None = None
    authority_proposal: dict[str, Any] | None = None

    llm_meta: dict[str, str] | None = None

    if ops.is_enabled("AG-002"):
        llm_cfg = resolve_llm_config(get_settings())
        llm_result = (
            classify_with_llm(config=llm_cfg, scrubbed_text=cleaned_text)
            if llm_cfg is not None
            else None
        )
        if llm_result is not None:
            sub_category = str(llm_result["sub_category_code"])
            lane_blocked = lane_blocked or bool(llm_result["lane_blocked"])
            reliability_score = int(round(float(llm_result["confidence"]) * 100))
            llm_meta = {
                "provider": str(llm_result["provider"]),
                "model": str(llm_result["model"]),
            }
        else:
            classification = classify_road_incident(normalized_text=cleaned_text)
            sub_category = str(classification["sub_category_code"])
            reliability_score = int(round(float(classification["confidence"]) * 100))

        sev = assess_severity(
            sub_category_code=sub_category,
            road_class=road_class,
            lane_blocked=lane_blocked,
        )
        severity = str(sev["severity"])
        severity_score = int(sev["score"])
        safety_advisory = assess_public_safety(
            sub_category_code=sub_category,
            normalized_text=cleaned_text,
            lane_blocked=lane_blocked,
        )
        is_triaged = True

    if ops.is_enabled("AG-004"):
        authority_proposal = identify_authority(road_class=road_class)
        is_triaged = True

    return {
        "sub_category_code": sub_category,
        "severity": severity,
        "severity_score": severity_score,
        "reliability_score": reliability_score,
        "is_ai_triaged": is_triaged,
        "safety_advisory": safety_advisory,
        "proposed_authority": authority_proposal,
        "llm_meta": llm_meta,
    }
