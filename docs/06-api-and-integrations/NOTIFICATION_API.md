# Notification API (`API-036` – `API-037`)

- **`API-036` (`GET /api/v1/notifications`):** Paginated in-app notifications for the authenticated user (`DB-024`).
- **`API-037` (`PATCH /api/v1/notifications/{id}/read`):** Marks notification read.
- **Outbound Channels:** Push (Expo/FCM/APNs), SMS (OTP & critical alerts), Email (auth & HITL-approved dossiers).
