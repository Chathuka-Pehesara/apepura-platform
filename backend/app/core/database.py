"""SQLAlchemy 2.0 declarative base, async engine/session factory, and UUIDv7 helpers."""

from __future__ import annotations

import os
import time
import uuid

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings


def generate_uuid7() -> uuid.UUID:
    """Generate a time-ordered UUIDv7 (RFC 9562) for primary keys (ADR-005)."""
    timestamp_ms = time.time_ns() // 1_000_000
    rand_a = int.from_bytes(os.urandom(2), "big") & 0x0FFF
    rand_b = int.from_bytes(os.urandom(8), "big") & 0x3FFFFFFFFFFFFFFF

    uuid_int = (timestamp_ms & 0xFFFFFFFFFFFF) << 80
    uuid_int |= 0x7 << 76
    uuid_int |= rand_a << 64
    uuid_int |= 0x2 << 62
    uuid_int |= rand_b
    return uuid.UUID(int=uuid_int)


class Base(DeclarativeBase):
    """Shared SQLAlchemy declarative base for all platform entities."""


_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Return lazily-created async SQLAlchemy engine backed by DATABASE_URL."""
    global _engine
    if _engine is None:
        cfg = get_settings()
        _engine = create_async_engine(cfg.database_url, pool_pre_ping=True, future=True)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return lazily-created async session maker."""
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    return _session_factory
