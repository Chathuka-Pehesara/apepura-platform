"""Unit tests for Sri Lanka ADM1-4 and OSM Road Seed ETL (TASK-008)."""

import json
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from infra.scripts.seed_srilanka_gis import (  # noqa: E402
    infer_srilanka_road_class,
    main,
    parse_cod_ab_feature,
    parse_osm_road_feature,
)


def test_infer_srilanka_road_class_maps_national_provincial_and_local() -> None:
    """Verify RDA (E/A/B), PRDA (C/D), and Local Authority (R) road class inference."""
    assert infer_srilanka_road_class("motorway", "E01") == "E"
    assert infer_srilanka_road_class("primary", "A001") == "A"
    assert infer_srilanka_road_class("secondary", "B084") == "B"
    assert infer_srilanka_road_class("secondary") == "C"
    assert infer_srilanka_road_class("tertiary") == "D"
    assert infer_srilanka_road_class("residential") == "R"
    assert infer_srilanka_road_class("unknown_tag") == "UNKNOWN"


def test_parse_cod_ab_feature_extracts_pcodes_and_multipolygon() -> None:
    """Verify OCHA COD-AB GeoJSON feature parsing for ADM3 (DSD)."""
    feature = {
        "type": "Feature",
        "properties": {
            "ADM3_PCODE": "LK1103",
            "ADM2_PCODE": "LK11",
            "ADM3_EN": "Colombo",
            "ADM3_SI": "කොළඹ",
            "ADM3_TA": "கொழும்பு",
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [[[79.84, 6.92], [79.86, 6.92], [79.86, 6.94], [79.84, 6.92]]],
        },
    }
    rec = parse_cod_ab_feature(feature, adm_level=3)
    assert rec.pcode == "LK1103"
    assert rec.parent_pcode == "LK11"
    assert rec.name_en == "Colombo"
    assert rec.name_si == "කොළඹ"
    assert rec.wkt.startswith("MULTIPOLYGON(")


def test_parse_osm_road_feature_and_cli_dry_run(tmp_path: Path) -> None:
    """Verify OSM road parsing and CLI --dry-run execution without DB/Docker."""
    road_fc: dict[str, Any] = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "osm_id": 123456,
                    "name": "Galle Road",
                    "ref": "A002",
                    "highway": "trunk",
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[79.85, 6.90], [79.855, 6.89]],
                },
            }
        ],
    }
    roads_file = tmp_path / "roads.geojson"
    roads_file.write_text(json.dumps(road_fc), encoding="utf-8")

    rec = parse_osm_road_feature(road_fc["features"][0])
    assert rec.osm_way_id == 123456
    assert rec.inferred_road_class == "A"
    assert rec.wkt.startswith("LINESTRING(")

    exit_code = main(["--roads-file", str(roads_file), "--dry-run"])
    assert exit_code == 0
