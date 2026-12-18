"""AG-004 & SK-005: Authority Identification Agent and Skill."""

from __future__ import annotations

from typing import Any

from agents.graphs.intake_graph import IncidentGraphState

_RDA_CLASSES = frozenset({"E", "A", "B"})
_PRDA_CLASSES = frozenset({"C", "D"})


def identify_authority(
    *,
    road_class: str | None,
    adm3: str | None = None,
    adm4: str | None = None,
    province: str | None = None,
) -> dict[str, Any]:
    """SK-005: Propose responsible authority from road class + ADM3/4, always is_confirmed=False."""
    normalized = (road_class or "R").strip().upper()

    if normalized in _RDA_CLASSES:
        authority_type = "RDA"
        authority_name = "Road Development Authority (RDA)"
        confidence = 0.92
        rationale = f"National/Expressway road class {normalized} falls under RDA jurisdiction."
    elif normalized in _PRDA_CLASSES:
        authority_type = "PRDA"
        prov_label = f" ({province})" if province else ""
        authority_name = f"Provincial Road Development Authority{prov_label}"
        confidence = 0.89
        rationale = f"Provincial road class {normalized} falls under PRDA jurisdiction."
    else:
        authority_type = "LOCAL_AUTHORITY"
        area = adm4 or adm3 or "Local Area"
        authority_name = f"Local Authority - {area}"
        confidence = 0.88 if (adm3 or adm4) else 0.72
        rationale = f"Local/unclassified road ({normalized}) routed to {authority_name}."

    return {
        "authority_type": authority_type,
        "authority_name": authority_name,
        "road_class": normalized,
        "adm3": adm3,
        "adm4": adm4,
        "confidence": confidence,
        "rationale": rationale,
        "is_confirmed": False,  # BR-012: AI proposals are never pre-confirmed
    }


def ag004_node(state: IncidentGraphState) -> dict[str, Any]:
    """AG-004 LangGraph node: identify proposed responsible authority."""
    geo = state.get("geo_context") or {}
    proposal = identify_authority(
        road_class=geo.get("road_class"),
        adm3=geo.get("adm3"),
        adm4=geo.get("adm4"),
        province=geo.get("province"),
    )
    return {"proposed_authority": proposal}
