"""TC-017: Tests for AG-004 & SK-005 Authority Identification Agent."""

from __future__ import annotations

from typing import Any, cast

from agents.graphs.intake_graph import IncidentGraphState
from agents.nodes.ag004_authority import ag004_node, identify_authority


def test_tc017_sk005_routes_road_classes_and_never_confirms() -> None:
    rda = identify_authority(road_class="A", adm3="Colombo")
    assert rda["authority_type"] == "RDA"
    assert rda["is_confirmed"] is False

    prda = identify_authority(road_class="C", province="Western")
    assert prda["authority_type"] == "PRDA"
    assert prda["is_confirmed"] is False

    local = identify_authority(road_class="R", adm3="Kaduwela", adm4="Battaramulla")
    assert local["authority_type"] == "LOCAL_AUTHORITY"
    assert "Battaramulla" in local["authority_name"]
    assert local["is_confirmed"] is False


def test_tc017_ag004_node_updates_proposed_authority() -> None:
    state = cast(
        IncidentGraphState,
        cast(
            Any,
            {
                "geo_context": {
                    "road_class": "E",
                    "adm3": "Homagama",
                    "adm4": "Kottawa",
                }
            },
        ),
    )
    result = ag004_node(state)
    proposed = result["proposed_authority"]
    assert proposed["authority_type"] == "RDA"
    assert proposed["is_confirmed"] is False
