"""AG-007: Proactive Risk & Cross-Incident Discovery Graph (TASK-054, BR-010, BR-012)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CorridorIncident:
    """Minimal incident snapshot for batch cross-incident reasoning."""

    incident_id: str
    road_code: str
    category_code: str
    severity: str


def discover_corridor_risks(incidents: list[CorridorIncident]) -> dict[str, Any]:
    """Link drainage + flooding incidents on the same corridor and emit unconfirmed advisories."""
    by_road: dict[str, list[CorridorIncident]] = defaultdict(list)
    for inc in incidents:
        by_road[inc.road_code.upper()].append(inc)

    links: list[dict[str, Any]] = []
    advisories: list[dict[str, Any]] = []

    for road_code, group in by_road.items():
        drains = [i for i in group if "DRAIN" in i.category_code.upper()]
        floods = [i for i in group if "FLOOD" in i.category_code.upper()]

        for d in drains:
            for f in floods:
                links.append(
                    {
                        "source_incident_id": d.incident_id,
                        "target_incident_id": f.incident_id,
                        "relationship_type": "POSSIBLE_ROOT_CAUSE",
                        "road_code": road_code,
                    }
                )

        if drains and floods:
            advisories.append(
                {
                    "road_code": road_code,
                    "label": "UNCONFIRMED_RISK_ADVISORY",
                    "is_confirmed_incident": False,  # BR-012
                    "related_incident_count": len(drains) + len(floods),
                    "summary": (
                        f"Repeated drainage ({len(drains)}) and flooding ({len(floods)}) reports "
                        f"along road {road_code}. Inspection recommended."
                    ),
                }
            )

    return {"links": links, "advisories": advisories}
