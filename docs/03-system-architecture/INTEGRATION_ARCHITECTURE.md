# Integration Architecture

---

## 1. Internal Integration (Event-Driven Async)
- Core Backend publishes domain events (`report.submitted`, `evidence.added`, `incident.verification_requested`) to Redis Streams / ARQ.
- LangGraph Agent Workers consume events idempotently using `event_id` + `report_id`.
- Agents call back into domain data **only** via `MCP-001`–`MCP-008` (authenticated via short-lived internal service JWTs).

---

## 2. External Integrations (Verified & Realistic)

| Integration | Purpose | Status / Strategy |
| :--- | :--- | :--- |
| **SMS Gateway (Sri Lanka Aggregator)** | Phone OTP delivery (`FR-001`) | Pluggable adapter (`Notify.lk` / `Dialog` / `Twilio` configurable via env). |
| **Email / SMTP (SES / Postmark)** | Auth emails & HITL-approved Authority Dossiers | Standard SMTP/API with DKIM/SPF; **never** triggered autonomously by AI. |
| **Push Notifications (Expo / FCM / APNs)** | Citizen status updates & safety alerts | Async worker via `MCP-005`. |
| **OpenStreetMap / Geofabrik** | Road network & vector tiles | Periodic offline batch sync into PostGIS (`DB-012`); zero runtime dependency on external OSM APIs. |
| **OCHA HDX (COD-AB)** | Sri Lanka ADM1–ADM4 boundaries | Periodic offline GeoPackage import into PostGIS (`DB-011`). |
| **Government / Authority APIs** | Direct ticket submission | **None assumed at launch.** Future webhooks/REST adapters added per MOU in Phase 3+. |
