# PostGIS Spatial Design

---

## 1. Coordinate Reference Systems
- **Storage & Storage Queries:** `GEOGRAPHY(Point, 4326)` for accurate meter-based distance calculations (`ST_DWithin(geom, target, 100)`) without manual UTM zone projection.
- **Map Tile & Bounding Box Queries:** `GEOMETRY(Point, 4326)` indexed with `GIST` for fast `ST_MakeEnvelope` viewport filtering.

## 2. Sri Lanka Geospatial Datasets
1. **Administrative Boundaries (`DB-011`):** Imported from OCHA COD-AB (Survey Department of Sri Lanka) covering:
   - `ADM0` (1 Country) → `ADM1` (9 Provinces) → `ADM2` (25 Districts) → `ADM3` (339 DSDs) → `ADM4` (14,043 GNDs).
   - Indexed via `GIST(geom)` for < 5ms point-in-polygon reverse geocoding.
2. **Road Network (`DB-012`):** Imported from Geofabrik Sri Lanka `.osm.pbf` extract.
   - Snapping query uses `ST_DWithin` (50m radius) ordered by `ST_Distance` to identify `road_name`, `road_code` (e.g., `A001`, `B084`), and `osm_highway`.
   - `verified_road_class` overrides `inferred_road_class` whenever curated RDA/PRDA/Local Authority data is available.
