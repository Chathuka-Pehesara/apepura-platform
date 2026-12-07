# Frontend Architecture (Web — Next.js)

---

## 1. Multi-Persona Web Application

A single Next.js (App Router, TypeScript) codebase serves three distinct, route-isolated experiences:
1. **Public & Citizen Web (`/`):** MapLibre GL hazard map, 60-second web reporting wizard, incident detail pages (SEO-friendly), citizen report tracker.
2. **Authority Dashboard (`/authority/*`):** Protected by `ROLE-06`/`ROLE-07` + `organization_id` middleware. Priority queue, jurisdiction map, evidence review, repair upload.
3. **Admin & Moderation Console (`/admin/*`):** Protected by `ROLE-04`/`ROLE-08`/`ROLE-09`. Moderation queue, HITL dossier approval, Authority/Category config, LangGraph trace links.

---

## 2. Key Technical Patterns
- **i18n (`next-intl`):** Locale routing (`/en`, `/si`, `/ta`) with Noto Sans Sinhala and Noto Sans Tamil font optimization.
- **Low-Bandwidth Optimization:** Server Components for initial load, dynamic imports for MapLibre GL, WebP image rendering with lazy loading.
- **API Client:** OpenAPI-generated TypeScript client + TanStack Query for caching and optimistic UI updates.
