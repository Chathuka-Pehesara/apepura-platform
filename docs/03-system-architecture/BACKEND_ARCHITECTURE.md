# Backend Architecture

> **Diagram Reference:** `DIA-003` (Backend Modular Monolith Architecture)

---

## 1. Modular Monolith Package Layout (`backend/app/`)

Each module owns its **routers**, **schemas (Pydantic)**, **services (deterministic logic)**, and **repositories (SQLAlchemy 2.0 async)**. Cross-module calls go strictly through public service interfaces—never direct cross-module table joins that bypass business rules.

```text
backend/app/
├── core/               # Config, security/JWT, RBAC/ABAC dependencies, OTel, audit logger
├── modules/
│   ├── auth/           # Registration, OTP, JWT refresh, PDPA consent & erasure
│   ├── reports/        # Citizen Report (DB-005) intake, idempotency, presigned uploads
│   ├── incidents/      # Consolidated Incident (DB-006), state machine, timeline
│   ├── community/      # Confirmations (DB-009), comments, abuse flags, reliability score
│   ├── geo/            # PostGIS ADM1-4 reverse geocoding, OSM road snapping, clustering
│   ├── authorities/    # Authority Directory (DB-013), jurisdiction rules (DB-014), dossiers
│   ├── resolution/     # Follow-up tasks, repair evidence, verification gates
│   ├── notifications/  # Push, SMS, email templates (si/ta/en)
│   └── admin/          # Category schemas, user/role admin, AI/MCP config, audit viewer
└── workers/            # Media scanner worker, SLA reminder worker, AI event publisher
```

---

## 2. Deterministic vs. Agentic Boundary

- **Deterministic Services (Always On):** Auth, CRUD, PostGIS ADM1–ADM4 containment, OSM nearest-road query, Evidence Reliability Score formula, State Machine transition guards, Audit logging.
- **Agentic Workers (Async Enhancement):** Voice transcription, multimodal damage analysis, semantic duplicate scoring, authority disambiguation reasoning, dossier narrative drafting, before/after repair comparison.
