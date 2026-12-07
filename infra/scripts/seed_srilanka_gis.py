"""Sri Lanka ADM1-ADM4 (OCHA COD-AB) and OSM Road Network Seed ETL (TASK-008).

Loads:
- Administrative Boundaries (DB-011): ADM0..ADM4 from OCHA COD-AB GeoJSON / GeoPackage.
- Road Segments (DB-012): OpenStreetMap roads with Sri Lankan road class inference.

Usage:
    python infra/scripts/seed_srilanka_gis.py --adm-file data/lk_adm.geojson --adm-level 3 --dry-run
    python infra/scripts/seed_srilanka_gis.py --roads-file data/lk_roads.geojson --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_ROAD_CODE_E_RE = re.compile(r"^E\d{1,3}$", re.IGNORECASE)
_ROAD_CODE_A_RE = re.compile(r"^(?:A|AA|AB|AC)\d{1,3}$", re.IGNORECASE)
_ROAD_CODE_B_RE = re.compile(r"^B\d{1,4}$", re.IGNORECASE)

_OSM_HIGHWAY_TO_CLASS: dict[str, str] = {
    "motorway": "E",
    "motorway_link": "E",
    "trunk": "A",
    "trunk_link": "A",
    "primary": "B",
    "primary_link": "B",
    "secondary": "C",
    "secondary_link": "C",
    "tertiary": "D",
    "tertiary_link": "D",
    "residential": "R",
    "unclassified": "R",
    "living_street": "R",
    "service": "R",
    "track": "R",
    "footway": "R",
    "pedestrian": "R",
}


@dataclass(frozen=True)
class AdminRegionRecord:
    """Normalized record ready for DB-011 (administrative_regions) upsert."""

    country_code: str
    adm_level: int
    pcode: str
    parent_pcode: str | None
    name_en: str
    name_si: str | None
    name_ta: str | None
    wkt: str


@dataclass(frozen=True)
class RoadSegmentRecord:
    """Normalized record ready for DB-012 (road_segments) upsert."""

    osm_way_id: int
    road_name: str | None
    road_code: str | None
    osm_highway: str
    inferred_road_class: str
    wkt: str


def infer_srilanka_road_class(osm_highway: str, road_code: str | None = None) -> str:
    """Infer Sri Lankan road class (E/A/B/C/D/R/UNKNOWN) from road code & OSM highway tag."""
    if road_code:
        code = road_code.strip().split(";")[0].strip()
        if _ROAD_CODE_E_RE.match(code):
            return "E"
        if _ROAD_CODE_A_RE.match(code):
            return "A"
        if _ROAD_CODE_B_RE.match(code):
            return "B"
    return _OSM_HIGHWAY_TO_CLASS.get(osm_highway.strip().lower(), "UNKNOWN")


def _ring_to_wkt(ring: list[list[float]]) -> str:
    return "(" + ", ".join(f"{pt[0]} {pt[1]}" for pt in ring) + ")"


def _geometry_to_multipolygon_wkt(geometry: dict[str, Any]) -> str:
    gtype = geometry.get("type")
    coords = geometry.get("coordinates", [])
    if gtype == "Polygon":
        polys = [coords]
    elif gtype == "MultiPolygon":
        polys = coords
    else:
        raise ValueError(f"Unsupported administrative geometry type: {gtype}")
    poly_strs = [
        "(" + ", ".join(_ring_to_wkt(ring) for ring in poly) + ")"
        for poly in polys
    ]
    return f"MULTIPOLYGON({', '.join(poly_strs)})"


def _geometry_to_linestring_wkt(geometry: dict[str, Any]) -> str:
    gtype = geometry.get("type")
    coords = geometry.get("coordinates", [])
    if gtype != "LineString" or len(coords) < 2:
        raise ValueError(f"Expected LineString with >=2 points, got {gtype}")
    pts = ", ".join(f"{pt[0]} {pt[1]}" for pt in coords)
    return f"LINESTRING({pts})"


def parse_cod_ab_feature(
    feature: dict[str, Any],
    *,
    adm_level: int,
    country_code: str = "LK",
) -> AdminRegionRecord:
    """Parse an OCHA COD-AB GeoJSON feature into an AdminRegionRecord."""
    props = feature.get("properties", {})
    pcode_key = f"ADM{adm_level}_PCODE"
    parent_key = f"ADM{adm_level - 1}_PCODE" if adm_level > 0 else None

    pcode = props.get(pcode_key) or props.get("pcode")
    if not pcode:
        raise ValueError(f"Missing {pcode_key} in feature properties")

    name_en = props.get(f"ADM{adm_level}_EN") or props.get("name_en") or str(pcode)
    name_si = props.get(f"ADM{adm_level}_SI") or props.get("name_si")
    name_ta = props.get(f"ADM{adm_level}_TA") or props.get("name_ta")
    parent_pcode = props.get(parent_key) if parent_key else None

    wkt = _geometry_to_multipolygon_wkt(feature["geometry"])
    return AdminRegionRecord(
        country_code=country_code,
        adm_level=adm_level,
        pcode=str(pcode),
        parent_pcode=str(parent_pcode) if parent_pcode else None,
        name_en=str(name_en),
        name_si=str(name_si) if name_si else None,
        name_ta=str(name_ta) if name_ta else None,
        wkt=wkt,
    )


def parse_osm_road_feature(feature: dict[str, Any]) -> RoadSegmentRecord:
    """Parse an OpenStreetMap GeoJSON road feature into a RoadSegmentRecord."""
    props = feature.get("properties", {})
    raw_id = props.get("osm_id") or props.get("osm_way_id") or feature.get("id")
    if raw_id is None:
        raise ValueError("Missing osm_id / osm_way_id on road feature")

    osm_way_id = int(str(raw_id).split("/")[-1])
    osm_highway = str(props.get("highway") or props.get("osm_highway") or "unknown")
    road_name = props.get("name") or props.get("road_name")
    road_code = props.get("ref") or props.get("road_code")
    inferred_class = infer_srilanka_road_class(osm_highway, road_code)
    wkt = _geometry_to_linestring_wkt(feature["geometry"])

    return RoadSegmentRecord(
        osm_way_id=osm_way_id,
        road_name=str(road_name) if road_name else None,
        road_code=str(road_code) if road_code else None,
        osm_highway=osm_highway,
        inferred_road_class=inferred_class,
        wkt=wkt,
    )


def load_geojson_features(path: Path) -> list[dict[str, Any]]:
    """Load features from a GeoJSON FeatureCollection file."""
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if data.get("type") != "FeatureCollection":
        raise ValueError(f"Expected GeoJSON FeatureCollection in {path}")
    return list(data.get("features", []))


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Sri Lanka GIS ETL."""
    parser = argparse.ArgumentParser(description="Seed Sri Lanka ADM1-4 and OSM roads")
    parser.add_argument("--adm-file", type=Path, help="Path to OCHA COD-AB GeoJSON")
    parser.add_argument("--adm-level", type=int, default=3, help="ADM level (0..4)")
    parser.add_argument("--roads-file", type=Path, help="Path to OSM Roads GeoJSON")
    parser.add_argument("--dry-run", action="store_true", help="Parse and validate only")
    args = parser.parse_args(argv)

    adm_count = 0
    road_count = 0

    if args.adm_file:
        features = load_geojson_features(args.adm_file)
        adm_records = [
            parse_cod_ab_feature(feat, adm_level=args.adm_level) for feat in features
        ]
        adm_count = len(adm_records)

    if args.roads_file:
        features = load_geojson_features(args.roads_file)
        road_records = [parse_osm_road_feature(feat) for feat in features]
        road_count = len(road_records)

    mode = "DRY_RUN" if args.dry_run else "READY_FOR_DB_LOAD"
    print(f"[{mode}] Parsed {adm_count} admin regions and {road_count} road segments.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
