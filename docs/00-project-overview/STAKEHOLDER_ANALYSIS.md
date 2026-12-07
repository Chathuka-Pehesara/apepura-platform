# Stakeholder Analysis

> **Document Purpose:** Identify all primary, secondary, and institutional stakeholders, their incentives, concerns, and platform touchpoints.

---

## 1. Stakeholder Matrix

| Stakeholder Group | Role in Ecosystem | Key Needs & Incentives | Key Risks / Concerns | Platform Touchpoint |
| :--- | :--- | :--- | :--- | :--- |
| **Ordinary Citizens & Commuters** | Report hazards, view nearby issues, track progress. | Fast reporting (<60s), Sinhala/Tamil/English UI, low data usage, clear status updates. | Retaliation, privacy leakage (phone/home location), wasted effort if nothing changes. | Mobile App (Expo), Public Web Map (Next.js) |
| **Community Contributors & Moderators** | Confirm incidents, add photos, flag duplicates/abuse. | Accurate local safety warnings, transparent community impact, fair moderation tools. | Brigading/spam, harassment, moderation burnout. | Community Module, Moderation Queue |
| **Verified Community Representatives** | Local civil society, Grama Niladhari-level community leaders, neighborhood associations. | Structured evidence for local advocacy, reliable hazard alerts. | Misrepresentation of official authority status. | Verified Representative Badge & Dossier Export |
| **Road & Local Authorities (RDA, PRDAs, MCs, UCs, PSs)** | Inspect, prioritize, repair, and update incident status. | Clean, deduplicated, accurately located incident dossiers; zero spam; clear jurisdiction filtering. | Being overwhelmed by unverified noise or blamed for roads outside their jurisdiction. | Authority Dashboard (Phase 3+), Structured Email/PDF Dossiers |
| **Platform Engineering & Operations Team** | Build, operate, monitor, and govern the platform and AI agents. | Reliable CI/CD, AI cost control, observability, strict security & PDPA compliance. | LLM hallucinations, prompt injection, database/PostGIS bottlenecks. | Admin Console, LangSmith, OpenTelemetry |
| **Data Protection & Legal Regulators (DPA SL)** | Oversee PDPA compliance and citizen data rights. | Lawful consent, PII redaction, data erasure workflows, audit trails. | Unauthorized PII exposure or unconsented cross-border data transfers. | Privacy Settings, Audit Logs, Data Retention Jobs |
| **CSR / Development / Research Partners** | Fund public-interest operations or analyze urban/infrastructure data. | Aggregated, anonymized infrastructure analytics and measurable civic impact. | Data quality, ethical AI governance. | Anonymized Analytics Exports |

---

## 2. Engagement Strategy (Non-Partnered Launch)

Because the platform launches **independently** without pre-existing government agreements:
- **Citizens first:** Deliver immediate value to commuters and neighborhoods through transparent hazard mapping and community safety warnings.
- **Authority-friendly outputs:** Even before an authority logs into the Authority Dashboard, the platform generates clean, respectful, evidence-backed **Incident Intelligence Packages** (with exact coordinates, road class, photos, and chronology) that reduce authority triage effort.
- **No adversarial framing:** Present jurisdiction mapping as *"Likely Responsible Authority (Pending Confirmation)"* to maintain constructive relationships.
