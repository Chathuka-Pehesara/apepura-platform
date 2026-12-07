# Entity-Relationship Diagram

> **Diagram ID:** `DIA-013`  
> **Standalone Source:** [DATABASE_ERD.mmd](../diagrams/DATABASE_ERD.mmd)

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : assigned_to
    ROLES ||--o{ ROLE_PERMISSIONS : grants
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : included_in
    USERS ||--o{ CITIZEN_REPORTS : submits
    COMMUNITIES ||--o{ USERS : members
    INCIDENT_CATEGORIES ||--o{ CITIZEN_REPORTS : classifies
    INCIDENT_CATEGORIES ||--o{ INCIDENTS : classifies
    INCIDENTS ||--o{ CITIZEN_REPORTS : consolidates
    INCIDENTS ||--o{ EVIDENCE : has
    CITIZEN_REPORTS ||--o{ EVIDENCE : attaches
    INCIDENTS ||--o{ INCIDENT_CONFIRMATIONS : verified_by
    INCIDENTS }o--|| ADMINISTRATIVE_REGIONS : located_in
    INCIDENTS }o--o| ROAD_SEGMENTS : snapped_to
    AUTHORITIES ||--o{ JURISDICTION_MAPPINGS : governs
    INCIDENTS ||--o{ AUTHORITY_ASSIGNMENTS : routed_to
    AUTHORITIES ||--o{ AUTHORITY_ASSIGNMENTS : receives
    INCIDENTS ||--o{ FOLLOWUP_TASKS : tracks
    INCIDENTS ||--o{ COMMUNICATIONS : logs
    INCIDENTS ||--o{ RESOLUTIONS : closes_with
    RESOLUTIONS ||--o{ VERIFICATION_RECORDS : verified_by
    INCIDENTS ||--o{ AGENT_EXECUTIONS : analyzed_by
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ AUDIT_LOGS : triggers
```
