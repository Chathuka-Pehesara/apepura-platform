# Business Model & Sustainability

> **Core Principle (`BR-011`):** Citizen reporting, community verification, and public incident visibility must **always remain free**. Public safety reporting will never be placed behind a paywall.

---

## 1. Free Public-Interest Core vs. Institutional Services

| Tier | Target Audience | Features Included | Pricing Model |
| :--- | :--- | :--- | :--- |
| **Public Civic Core** | Citizens, Communities, Civil Society | Mobile/Web reporting, Sinhala/Tamil/English UI, public hazard map, community confirmations, status tracking, privacy controls. | **Free Forever** |
| **Authority Standard** | Local Authorities (PS, UC, MC), PRDAs | Jurisdiction-scoped Authority Dashboard, priority queues, evidence review, resolution status updates, citizen response tools. | **Free / Subsidized Basic Tier** (to encourage adoption) |
| **Institutional Intelligence** | Large Authorities, Urban Planners, Researchers, Insurers, Logistics | Cross-incident GIS analytics, predictive infrastructure risk heatmaps, historical degradation trends, custom API/export feeds. | **Paid Subscription / Licensing** |
| **CSR & Development Partnerships** | Telecoms, Banks, NGOs, Multilateral Donors | Sponsored regional rollouts, localized safety campaigns, open-data impact reports (zero ad-tracking or PII sharing). | **Grant / CSR Sponsorship** |

---

## 2. Operational Cost Drivers (Non-Fabricated Framework)

Actual unit costs depend on active user volume and must be benchmarked during Phase 1–2 load testing. Key cost categories to budget and monitor:

1. **Compute & Database Hosting:** FastAPI modular monolith, PostgreSQL + PostGIS + pgvector, Redis, and background workers.
2. **Object Storage & Bandwidth:** Citizen-uploaded photos/videos/voice notes (mitigated by client-side WebP/JPEG compression and lifecycle tiering).
3. **LLM & Multimodal AI Inference:**
   - Vision-language calls for road damage analysis (`SK-002`) and repair verification (`SK-010`).
   - Multilingual text/voice understanding (`SK-012`) and embeddings for deduplication (`SK-003`).
   - *Cost control:* Use deterministic spatial filtering *before* invoking LLMs; route simple classification to lightweight models (`flash`/`mini`) and reserve heavy reasoning models for complex synthesis.
4. **Maps & Geocoding:** OpenStreetMap + MapLibre GL (eliminates proprietary Google Maps per-load licensing fees; tile hosting/CDN costs remain).
5. **Notifications:** SMS/OTP verification gateways (Sri Lankan local SMS aggregators), push notifications (Expo/FCM/APNs — low/zero marginal cost), and transactional email.

---

## 3. Financial Governance Rules
- **No Data Monetization of PII:** Citizen personal data, phone numbers, and individual movement patterns are never sold.
- **Transparent AI Cost Caps:** Per-incident AI token budgets and daily rate limits prevent runaway inference bills during viral reporting spikes.
