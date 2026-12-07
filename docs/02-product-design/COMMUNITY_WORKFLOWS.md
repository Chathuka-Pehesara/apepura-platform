# Community Workflows

---

## 1. Anti-Manipulation & Evidence Reliability (`BR-002`, `FR-013`)

**Why no popularity voting?** Upvote/like counters allow coordinated groups to artificially inflate minor issues or bury critical hazards in underserved areas.

Instead, every Consolidated Incident computes an **Evidence Reliability Score (0–100)** from objective signals:
- **Independent Reporters (max 35 pts):** Unique verified accounts submitting distinct reports or confirmations within 50m.
- **Visual/Audio Evidence (max 30 pts):** Validated, non-duplicate photos/videos with coherent timestamps/locations.
- **Temporal Persistence (max 15 pts):** Confirmations spanning > 24 hours (proving the hazard wasn't transient).
- **Human/Moderator Verification (max 20 pts):** Verified by `ROLE-04` or `ROLE-05`.

---

## 2. Duplicate Prevention & Consolidation (`FR-010`, `FR-015`)
1. **Pre-Submission:** Client queries `GET /api/v1/incidents/nearby?lat=...&lng=...&radius=100` and prompts the user to confirm an existing incident instead of creating a duplicate.
2. **Post-Submission:** `AG-003` runs spatial + semantic similarity (`SK-003`).
   - Score ≥ 0.88 & distance ≤ 50m: Auto-link report to canonical Incident (logged in audit trail, reversible by Moderator).
   - Score 0.65–0.87: Flagged in Moderator Duplicate Queue for 1-click merge/reject.

---

## 3. Moderated Community Discussions (`FR-012`)
- Citizens can post factual updates (e.g., *"One lane blocked for trucks"*).
- Automated toxicity/spam filter runs before display; any user can flag a comment (`DB-026` abuse report).
- Moderators (`ROLE-04`) can hide comments without deleting audit history.
