# Environment Setup

1. **Prerequisites:** Docker Desktop, Python 3.12+, Node.js 20+ (`pnpm`), Expo CLI.
2. **Local Stack:** Copy `.env.example` → `.env` (sets `PLATFORM_NAME="Reality to Resolution"`, local MinIO, Redis, PostGIS+pgvector).
3. **Bootstrap:** `docker compose up -d postgres redis minio` → run Alembic migrations → run `infra/scripts/seed_srilanka_gis.py` (loads OCHA COD-AB ADM1–ADM4 & Geofabrik OSM road sample).
4. **AI Optional Mode:** Set `AI_ENABLED=false` to develop/test Phase 1 MVP without any LLM API keys.
