# Problem Statement & Sri Lankan Domain Research

> **Research Date:** 2026-12-07  
> **Verification Status:** Grounded in public official sources; gaps requiring institutional validation are explicitly flagged.

---

## 1. The Core Problem

Public infrastructure failures—particularly road damage, broken drainage, and localized flooding—directly impact citizen safety, livelihoods, and logistics. Yet the path from observing a problem to getting it fixed is broken on both sides:

1. **Fragmented Citizen Reporting:** Citizens rarely know whether a damaged road belongs to the **Road Development Authority (RDA)**, a **Provincial Road Development Authority (PRDA)**, or a **Local Authority** (Municipal Council, Urban Council, or Pradeshiya Sabha).
2. **Duplicate Overload:** Multiple commuters report the same hazard separately, creating noise without structured evidence aggregation.
3. **Lack of Evidence & Chronology:** Authorities receive vague complaints ("road is bad near junction") without GPS precision, severity context, or historical recurrence data.
4. **Opaque Resolution & Premature Closure:** Citizens have no independent way to track progress or verify whether a reported repair was actually completed.

---

## 2. Sri Lankan Road Administration Structure (Verified Research)

Sri Lanka's road network spans over 110,000–119,000 km and is split across three administrative tiers:

| Road Class | Administrative Body | Scope & Description | Verification Status |
| :--- | :--- | :--- | :--- |
| **Class E** (Expressways) | Central Government — **Road Development Authority (RDA)** (Ministry of Transport and Highways) | High-speed, controlled-access motorways (e.g., E01 Southern, E02 Outer Circular, E03 Colombo-Katunayake). | Verified ([rda.gov.lk](https://www.rda.gov.lk)) |
| **Class A & B** (Trunk / Main) | Central Government — **RDA** | Class A (AA, AB, AC) inter-provincial trunk routes (e.g., A1, A2, A9); Class B intra-provincial arterial roads. | Verified ([rda.gov.lk](https://www.rda.gov.lk)) |
| **Class C & D** (Provincial) | **Provincial Councils** via **Provincial Road Development Authorities (PRDAs)** | Class C major provincial collector roads; Class D minor provincial feeder roads. | Verified ([rda.gov.lk](https://www.rda.gov.lk), Provincial Council portals) |
| **Local / Class R Roads** | **341 Local Authorities**: Municipal Councils (MCs), Urban Councils (UCs), and Pradeshiya Sabhas (PSs) | Over 50–70% of total road length: residential streets, urban lanes, and rural/agricultural access tracks. | Verified ([rda.gov.lk](https://www.rda.gov.lk), [fslga.lk](https://www.fslga.lk)) |

---

## 3. Existing Civic Reporting Initiatives in Sri Lanka

| Initiative | Operator | Capabilities | Observed Gaps |
| :--- | :--- | :--- | :--- |
| **City Voice** | Ministry of Public Administration, Provincial Councils and Local Government | Android app for reporting garbage, broken roads, drainage, streetlights, fallen trees, unauthorized constructions; GPS tagging, photo upload, status tracking. | Government-operated; lacks cross-incident AI intelligence, independent community verification, and unified RDA/PRDA/Local Authority jurisdiction disambiguation. |

*(Verified via Google Play / smartcity.gov.lk / ps.gov.lk listings accessed 2026-12-07.)*

---

## 4. Available Geospatial & Administrative Datasets (Verified)

| Dataset | Source | Coverage & Granularity | Usage in Platform |
| :--- | :--- | :--- | :--- |
| **Sri Lanka COD-AB (Administrative Boundaries)** | UN OCHA HDX (sourced from Survey Department of Sri Lanka) | ADM0 (Country), ADM1 (9 Provinces), ADM2 (25 Districts), ADM3 (339 DSDs), ADM4 (14,043 GNDs) with official P-codes. Formats: `.shp`, `.gpkg`, GeoJSON. | Loaded into PostGIS for deterministic reverse geocoding and jurisdiction boundary lookups. |
| **Sri Lanka Road Network** | OpenStreetMap (Geofabrik daily `.osm.pbf` & HDX Roads of Sri Lanka) | Motorways, primary/secondary/tertiary, residential, service roads, footways, tracks. | Road segment snapping, road-name extraction, and baseline class hints (subject to verification). |

---

## 5. Legal & Cybersecurity Context (Verified)

1. **Personal Data Protection Act, No. 9 of 2022 (PDPA):** Enforced by the **Data Protection Authority of Sri Lanka (DPA)**. Mandates lawful processing, data minimization, data subject rights (access, rectification, erasure, withdrawal of consent), Data Protection Impact Assessments (DPIAs), and breach notifications.
2. **Sri Lanka CERT\|CC Guidelines:** Requires OWASP-aligned web security, mandatory HTTPS, strict input validation, and malware scanning on file uploads for public-facing civic/government-adjacent platforms.

---

## 6. Explicit Research Gaps & Unconfirmed Assumptions

| Gap / Assumption | Status | Required Validation Action |
| :--- | :--- | :--- |
| **Exact PRDA & Local Authority Road Ownership Boundaries** | **Gap** — OSM `highway=*` tags do not reliably encode Class C/D vs. Pradeshiya Sabha ownership. | Manual curation & verification with provincial/local road inventories during Phase 3. |
| **Authority Official Complaint APIs** | **Unconfirmed** — No public REST APIs exist for RDA, PRDAs, or most Local Authorities. | Assume **zero** automated government APIs at launch; use verified manual directories (email, web forms, postal/reference templates). |
| **City Voice Interoperability** | **Unconfirmed** — No public documentation of external API access to City Voice. | Treat City Voice as an independent parallel channel; do not assume integration. |
