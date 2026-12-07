# External Integrations

| System | Purpose | Protocol / Auth | Failure Mode & Fallback |
| :--- | :--- | :--- | :--- |
| **Sri Lanka SMS Aggregator** | OTP & urgent alerts | HTTPS REST + API Key | Fallback to Email OTP if SMS gateway returns 5xx. |
| **Email Service (SES/Postmark)** | Transactional & HITL dossiers | SMTP/HTTPS + DKIM/SPF | Exponential retry queue; manual PDF download fallback. |
| **LLM Providers (Gemini / OpenAI)** | Agentic reasoning & vision | HTTPS + API Key | Multi-provider fallback; deterministic manual triage if all down (`BR-007`). |
| **OCHA HDX / Geofabrik OSM** | Offline batch GIS updates | Scheduled ETL script | Zero runtime dependency; previous PostGIS snapshot remains active. |
| **Government Portals** | Official complaint submission | **Manual / None at launch** | Prepared dossiers exported as PDF/Email for human-approved submission. |
