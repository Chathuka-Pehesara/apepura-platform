# Master API Specification (`API-001` – `API-042`)

| ID | Method & Path | Domain | Auth Roles | Linked FR |
| :--- | :--- | :--- | :--- | :--- |
| `API-001` | `POST /api/v1/auth/otp/request` | Auth | Public | `FR-001` |
| `API-002` | `POST /api/v1/auth/otp/verify` | Auth | Public | `FR-001` |
| `API-003` | `POST /api/v1/auth/refresh` | Auth | Authenticated | `FR-001` |
| `API-004` | `POST /api/v1/auth/logout` | Auth | Authenticated | `FR-001` |
| `API-005` | `GET /api/v1/users/me` | Auth/Profile | `ROLE-02`–`09` | `FR-008` |
| `API-006` | `PATCH /api/v1/users/me/preferences` | Auth/Profile | `ROLE-02`–`09` | `FR-002`, `FR-008` |
| `API-007` | `POST /api/v1/users/me/pdpa-export` | PDPA | `ROLE-02`–`09` | `FR-008` |
| `API-008` | `POST /api/v1/users/me/pdpa-erasure` | PDPA | `ROLE-02`–`09` | `FR-008` |
| `API-009` | `POST /api/v1/reports` | Reports | `ROLE-02`–`05` | `FR-003`, `FR-005` |
| `API-010` | `POST /api/v1/reports/{id}/media-presign` | Media | `ROLE-02`–`05` | `FR-003` |
| `API-011` | `GET /api/v1/reports/mine` | Reports | `ROLE-02`–`05` | `FR-007` |
| `API-012` | `GET /api/v1/incidents` | Incidents | Public (`ROLE-01`+) | `FR-006` |
| `API-013` | `GET /api/v1/incidents/nearby` | Incidents | Public (`ROLE-01`+) | `FR-010` |
| `API-014` | `GET /api/v1/incidents/{id}` | Incidents | Public (`ROLE-01`+) | `FR-007` |
| `API-015` | `GET /api/v1/incidents/{id}/timeline` | Incidents | Public (`ROLE-01`+) | `FR-007` |
| `API-016` | `PATCH /api/v1/incidents/{id}/status` | Incidents | `ROLE-04`, `06`, `08`, `09` | `FR-032`, `FR-035` |
| `API-017` | `POST /api/v1/incidents/{id}/merge` | Incidents | `ROLE-04`, `08`, `09` | `FR-015`, `FR-018` |
| `API-018` | `POST /api/v1/incidents/{id}/reopen` | Incidents | `ROLE-02`–`05`, `08` | `FR-036` |
| `API-019` | `POST /api/v1/incidents/{id}/confirm` | Community | `ROLE-02`–`05` | `FR-009` |
| `API-020` | `POST /api/v1/incidents/{id}/evidence` | Community | `ROLE-02`–`06` | `FR-011`, `FR-034` |
| `API-021` | `GET /api/v1/incidents/{id}/comments` | Community | Public | `FR-012` |
| `API-022` | `POST /api/v1/incidents/{id}/comments` | Community | `ROLE-02`–`06` | `FR-012` |
| `API-023` | `POST /api/v1/moderation/flags` | Community | `ROLE-02`–`09` | `FR-012`, `FR-045` |
| `API-024` | `POST /api/v1/incidents/{id}/safety-warnings` | Community | `ROLE-04`, `05`, `08` | `FR-014` |
| `API-025` | `GET /api/v1/authorities` | Authorities | Public | `FR-027` |
| `API-026` | `GET /api/v1/authorities/{id}` | Authorities | Public | `FR-027` |
| `API-027` | `GET /api/v1/authority-dashboard/incidents` | Authority | `ROLE-06`, `07` | `FR-037`, `FR-038` |
| `API-028` | `POST /api/v1/authority-dashboard/incidents/{id}/updates` | Authority | `ROLE-06`, `07` | `FR-039` |
| `API-029` | `GET /api/v1/authority-dashboard/analytics` | Authority | `ROLE-07` | `FR-040` |
| `API-030` | `GET /api/v1/dossiers/pending` | HITL | `ROLE-04`, `08`, `09` | `FR-030` |
| `API-031` | `POST /api/v1/dossiers/{id}/approve` | HITL | `ROLE-04`, `08`, `09` | `FR-030` |
| `API-032` | `POST /api/v1/dossiers/{id}/reject` | HITL | `ROLE-04`, `08`, `09` | `FR-030` |
| `API-033` | `GET /api/v1/agents/executions` | Agent Ops | `ROLE-09` | `FR-044` |
| `API-034` | `POST /api/v1/agents/incidents/{id}/retrigger` | Agent Ops | `ROLE-08`, `09` | `FR-044` |
| `API-035` | `PATCH /api/v1/agents/{agent_id}/toggle` | Agent Ops | `ROLE-09` | `FR-044` |
| `API-036` | `GET /api/v1/notifications` | Notifications | `ROLE-02`–`09` | `FR-007` |
| `API-037` | `PATCH /api/v1/notifications/{id}/read` | Notifications | `ROLE-02`–`09` | `FR-007` |
| `API-038` | `GET /api/v1/categories` | Config | Public | `FR-042` |
| `API-039` | `POST /api/v1/admin/categories` | Admin | `ROLE-09` | `FR-042` |
| `API-040` | `POST /api/v1/admin/authorities` | Admin | `ROLE-08`, `09` | `FR-043` |
| `API-041` | `GET /api/v1/admin/audit-logs` | Admin | `ROLE-08`, `09` | `FR-045` |
| `API-042` | `GET /api/v1/health` | Ops | Public | `NFR-003` |
