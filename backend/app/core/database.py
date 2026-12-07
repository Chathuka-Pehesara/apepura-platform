"""SQLAlchemy 2.0 declarative base and UUIDv7/timestamp helpers (ADR-005)."""

import os
import time
import uuid

from sqlalchemy.orm import DeclarativeBase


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
