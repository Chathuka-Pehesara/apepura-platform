# User Journeys

> **Diagram Reference:** See `DIA-008` in [USER_JOURNEYS.mmd](../diagrams/USER_JOURNEYS.mmd).

---

## 1. Citizen: 60-Second Road Hazard Report (`UC-002`)

1. **Open App / Web:** Citizen selects preferred language (`si` / `ta` / `en`).
2. **Tap "Report Issue":** App requests GPS (or offers instant manual map pin fallback if GPS is weak/denied).
3. **Nearby Duplicate Check (`FR-010`):** Map shows any open incidents within 100m. Citizen can tap *"Confirm This Issue"* (2 taps) or *"Report New Issue"*.
4. **Capture Evidence:** Citizen takes 1–5 photos (compressed client-side to ≤ 500 KB) and optionally records a 30s voice note or types a brief note.
5. **Submit:** Client sends `POST /api/v1/reports` with idempotency key. Backend saves `DB-005`, runs deterministic PostGIS ADM1–ADM4 lookup, and returns `201 Created` immediately.
6. **Quiet Background Intelligence:** LangGraph pipeline (`AG-001`→`AG-002`→`AG-003`→`AG-004`) classifies, deduplicates, and proposes the responsible authority without blocking the citizen.

---

## 2. Community Member: Verification & Safety Warning (`UC-005`, `UC-012`)

1. **Discover Nearby:** Citizen sees a high-severity hazard pin on the public map.
2. **Confirm & Enrich:** Taps *"Still Present"* and uploads a daylight photo showing waterlogging depth.
3. **Post-Repair Check:** When an authority marks the incident `PENDING_VERIFICATION`, nearby community contributors receive a prompt to confirm whether the road is actually repaired.

---

## 3. Authority Representative: Triage to Repair (`UC-011`, `UC-012`)

1. **Login:** Authority Rep (`ROLE-06`) logs into the Authority Dashboard, scoped strictly to their organization (e.g., *Colombo Municipal Council*).
2. **Priority Queue:** Filters by `Critical` / `High` severity and `Class R` local roads.
3. **Inspect Dossier:** Views consolidated evidence photos, GPS pin, road segment name, and community confirmations (zero citizen PII exposed).
4. **Update Status & Upload Proof:** Marks `IN_PROGRESS` with target date, then uploads post-repair photo to move to `PENDING_VERIFICATION`.
