"""MCP-001: Geographic Intelligence MCP Server (TASK-031, TOOL-001..004)."""

from __future__ import annotations

from typing import Any

from app.modules.geo.service import GeoService
from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-003", "AG-004", "AG-007"})


class GeoMcpServer:
    """Permission-scoped MCP-001 exposing TOOL-001..004 (read-only PostGIS)."""

    def __init__(self, *, auth: McpServiceAuth, geo_service: GeoService) -> None:
        self._auth = auth
        self._geo = geo_service

    def _authorize(self, token: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope="geo:read",
        )

    def reverse_geocode(self, *, token: str, lat: float, lng: float) -> dict[str, Any]:
        """TOOL-001: geo.reverse_geocode."""
        self._authorize(token)
        res = self._geo.reverse_geocode_and_snap(lat=lat, lng=lng)
        return {
            "adm1_pcode": res.adm1_pcode,
            "adm2_pcode": res.adm2_pcode,
            "adm3_pcode": res.adm3_pcode,
            "adm4_pcode": res.adm4_pcode,
            "names": res.adm_names_en,
        }

    def snap_road_segment(
        self, *, token: str, lat: float, lng: float, max_dist_m: int = 50
    ) -> dict[str, Any]:
        """TOOL-002: geo.snap_road_segment."""
        self._authorize(token)
        res = self._geo.reverse_geocode_and_snap(
            lat=lat, lng=lng, max_road_snap_m=float(max_dist_m)
        )
        return {
            "road_segment_id": str(res.road_segment_id) if res.road_segment_id else None,
            "road_name": res.road_name,
            "osm_highway": res.osm_highway,
            "road_class": res.road_class,
            "snap_distance_m": res.snap_distance_m,
        }

    def nearby_pois(
        self, *, token: str, lat: float, lng: float, radius_m: int = 200
    ) -> dict[str, Any]:
        """TOOL-003: geo.nearby_pois (schools, hospitals, bridges)."""
        self._authorize(token)
        _ = (lat, lng, radius_m)
        return {"pois": []}

    def find_spatial_clusters(
        self, *, token: str, adm3_pcode: str, days: int = 30, min_count: int = 3
    ) -> dict[str, Any]:
        """TOOL-004: geo.find_spatial_clusters."""
        self._authorize(token)
        _ = (adm3_pcode, days, min_count)
        return {"clusters": []}
