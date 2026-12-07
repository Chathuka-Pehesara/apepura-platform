# Authentication & PDPA API (`API-001` – `API-008`)

- **`API-001` (`POST /api/v1/auth/otp/request`):** Accepts `{phone_e164 | email, lang}`. Rate-limited to 3 req / 15 min per identifier (`SEC-002`).
- **`API-002` (`POST /api/v1/auth/otp/verify`):** Validates 6-digit OTP; locks for 15 min after 5 failures; returns `{access_token, refresh_token, user}`.
- **`API-007` / `API-008` (PDPA Rights):** Triggers async export bundle (JSON/ZIP) or PDPA erasure job (`FR-008`, `DB-001` PII anonymization).
