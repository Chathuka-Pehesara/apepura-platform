# Mobile Architecture (React Native + Expo)

> **Diagram Reference:** `DIA-004` (Mobile Application Architecture)

---

## 1. Core Design Goals
- **60-Second Reporting (`BR-001`):** Minimal steps: *Locate → Capture → Confirm/Submit*.
- **Offline-First Drafting (`FR-005`, `NFR-006`):** Uses `expo-sqlite` to persist draft reports (coordinates, compressed local image URIs, voice note URI, UUIDv4 idempotency key) when offline. Background sync (`expo-background-fetch` / NetInfo listener) uploads automatically when connectivity returns.
- **Low-Bandwidth Media (`NFR-005`):** `expo-image-manipulator` resizes photos to max 1280px width and compresses to ≤ 500 KB JPEG/WebP, stripping personal EXIF metadata while preserving validated coordinates.
- **Multilingual (`FR-002`):** `i18next` with bundled `si`, `ta`, and `en` dictionaries so language switching works offline.
- **GPS Fallback (`BR-013`):** If GPS accuracy > 50m or permission denied, prompts user with a draggable MapLibre pin centered on their selected DSD/town.
