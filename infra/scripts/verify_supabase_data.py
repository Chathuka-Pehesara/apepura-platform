"""Read-only verification script for hosted Supabase PostgreSQL data."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from app.core.database import get_engine  # noqa: E402


async def main() -> None:
    engine = get_engine()
    try:
        async with engine.connect() as conn:
            rev = (await conn.execute(text("SELECT version_num FROM alembic_version"))).scalar()
            print(f"Alembic revision: {rev}\n")

            for table in ("users", "incident_categories", "incidents", "citizen_reports"):
                count = (await conn.execute(text(f"SELECT COUNT(*) FROM {table}"))).scalar()
                print(f"{table}: {count} row(s)")

            print("\nLatest users (password hash hidden):")
            users = (
                await conn.execute(
                    text(
                        """
                        SELECT id, email, display_name, phone_e164,
                               (password_hash IS NOT NULL) AS has_password,
                               created_at
                        FROM users
                        ORDER BY created_at DESC
                        LIMIT 5
                        """
                    )
                )
            ).all()
            for u in users:
                print(f"  - {u.email} | name={u.display_name} | has_password={u.has_password}")

            print("\nLatest incidents (with PostGIS coordinates):")
            incs = (
                await conn.execute(
                    text(
                        """
                        SELECT reference_code, status, severity,
                               ST_Y(public_geom::geometry) AS lat,
                               ST_X(public_geom::geometry) AS lng,
                               created_at
                        FROM incidents
                        ORDER BY created_at DESC
                        LIMIT 5
                        """
                    )
                )
            ).all()
            for i in incs:
                print(
                    f"  - {i.reference_code} | {i.status} | ({i.lat:.4f}, {i.lng:.4f})"
                )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
