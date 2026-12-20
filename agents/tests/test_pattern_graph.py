"""TC-028 & TC-029: Tests for AG-007 Proactive Risk & Cross-Incident Discovery."""

from __future__ import annotations

from agents.graphs.pattern_graph import CorridorIncident, discover_corridor_risks


def test_tc028_tc029_links_drain_and_flood_as_unconfirmed_advisory() -> None:
    result = discover_corridor_risks(
        [
            CorridorIncident("d-1", "A1", "BLOCKED_DRAIN", "MEDIUM"),
            CorridorIncident("f-1", "A1", "ROAD_FLOODING", "HIGH"),
            CorridorIncident("p-1", "A2", "POTHOLE", "LOW"),
        ]
    )
    assert len(result["links"]) == 1
    assert result["links"][0]["relationship_type"] == "POSSIBLE_ROOT_CAUSE"
    assert len(result["advisories"]) == 1
    advisory = result["advisories"][0]
    assert advisory["label"] == "UNCONFIRMED_RISK_ADVISORY"
    assert advisory["is_confirmed_incident"] is False
    assert advisory["road_code"] == "A1"
