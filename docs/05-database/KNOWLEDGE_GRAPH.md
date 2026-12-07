# Incident Intelligence Knowledge Graph

---

## 1. Graph Model (PostgreSQL Edge Representation)

Rather than introducing a separate Neo4j cluster in MVP/Phase 4, the Incident Intelligence Graph is modeled natively in PostgreSQL via `incident_relationships` (`DB-020`) and foreign-key projections connecting:
- **Incidents (`DB-006`)** ↔ **Road Segments (`DB-012`)** ↔ **Administrative Regions (`DB-011`)**
- **Incidents (`DB-006`)** ↔ **Authorities (`DB-013`)** ↔ **Resolutions (`DB-018`)**
- **Incident → Incident Edges (`DB-020`):** `CAUSES` (e.g., blocked drain → road flooding), `RELATED_CORRIDOR`, `CLUSTER`.

## 2. Cross-Incident Reasoning (`AG-007`)
`AG-007` queries `TOOL-025` (`analytics.query_corridor_incidents`) along shared `road_segment_id` or 500m drainage buffers, creating `DB-020` edges with confidence scores so citizens and authorities see systemic root causes rather than isolated symptoms.
