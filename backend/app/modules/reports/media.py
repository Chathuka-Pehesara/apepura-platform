"""S3 Presigned Media Upload Service & Router (TASK-017, API-010, ADR-011, SEC-014)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, Protocol

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.database import generate_uuid7
from app.core.rate_limit import RateLimitRule, rate_limit_dependency
from app.core.rbac import Principal, RoleCode, require_roles

MAX_IMAGE_BYTES = 2 * 1024 * 1024
MAX_VIDEO_AUDIO_BYTES = 10 * 1024 * 1024
PRESIGN_TTL_SECONDS = 300

ALLOWED_MIME_TYPES: dict[str, tuple[Literal["IMAGE", "VIDEO", "AUDIO"], int]] = {
    "image/jpeg": ("IMAGE", MAX_IMAGE_BYTES),
    "image/png": ("IMAGE", MAX_IMAGE_BYTES),
    "image/webp": ("IMAGE", MAX_IMAGE_BYTES),
    "video/mp4": ("VIDEO", MAX_VIDEO_AUDIO_BYTES),
    "video/webm": ("VIDEO", MAX_VIDEO_AUDIO_BYTES),
    "audio/mpeg": ("AUDIO", MAX_VIDEO_AUDIO_BYTES),
    "audio/mp4": ("AUDIO", MAX_VIDEO_AUDIO_BYTES),
    "audio/ogg": ("AUDIO", MAX_VIDEO_AUDIO_BYTES),
    "audio/wav": ("AUDIO", MAX_VIDEO_AUDIO_BYTES),
    "audio/webm": ("AUDIO", MAX_VIDEO_AUDIO_BYTES),
}


class InvalidMediaError(ValueError):
    """Raised when MIME type is disallowed or file size exceeds limits (TC-023)."""


class MediaPresignPayload(BaseModel):
    """Request body for API-010 (POST /api/v1/reports/{report_id}/media-presign)."""

    mime_type: str = Field(min_length=3, max_length=100)
    file_size_bytes: int = Field(gt=0)


class MediaPresignResponse(BaseModel):
    """Response body for API-010."""

    evidence_id: uuid.UUID
    storage_key: str
    upload_url: str
    scan_status: Literal["PENDING"] = "PENDING"
    expires_in_seconds: int = PRESIGN_TTL_SECONDS


@dataclass
class EvidenceRecord:
    """In-memory representation of DB-008 (evidence) row."""

    id: uuid.UUID
    report_id: uuid.UUID
    media_type: str
    mime_type: str
    file_size_bytes: int
    storage_key: str
    scan_status: str = "PENDING"
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class PresignedUrlSigner(Protocol):
    """S3/MinIO presigned PUT URL generator interface."""

    def create_put_url(self, *, storage_key: str, mime_type: str, expires_in: int) -> str:
        """Return a short-lived presigned PUT URL."""
        ...


class LocalMockPresignedUrlSigner:
    """Deterministic presigned URL signer for local/unit tests without S3/MinIO."""

    def __init__(
        self, endpoint: str = "http://localhost:9000", bucket: str = "apepura-media"
    ) -> None:
        self._endpoint = endpoint.rstrip("/")
        self._bucket = bucket

    def create_put_url(self, *, storage_key: str, mime_type: str, expires_in: int) -> str:
        return f"{self._endpoint}/{self._bucket}/{storage_key}?X-Amz-Expires={expires_in}"


class EvidenceRepository(Protocol):
    """Persistence interface for DB-008 evidence records."""

    def save(self, record: EvidenceRecord) -> None:
        """Persist a new evidence record."""
        ...

    def get(self, evidence_id: uuid.UUID) -> EvidenceRecord | None:
        """Fetch an evidence record by ID."""
        ...


@dataclass
class InMemoryEvidenceRepository:
    """In-memory DB-008 store for unit testing without PostgreSQL."""

    _records: dict[uuid.UUID, EvidenceRecord] = field(default_factory=dict)

    def save(self, record: EvidenceRecord) -> None:
        self._records[record.id] = record

    def get(self, evidence_id: uuid.UUID) -> EvidenceRecord | None:
        return self._records.get(evidence_id)


class MediaPresignService:
    """Validates media metadata and issues short-lived presigned upload URLs."""

    def __init__(self, *, repo: EvidenceRepository, signer: PresignedUrlSigner) -> None:
        self._repo = repo
        self._signer = signer

    def create_presigned_upload(
        self, *, report_id: uuid.UUID, payload: MediaPresignPayload
    ) -> MediaPresignResponse:
        """Validate MIME & size, create PENDING DB-008 row, and return presigned PUT URL."""
        norm_mime = payload.mime_type.strip().lower()
        spec = ALLOWED_MIME_TYPES.get(norm_mime)
        if spec is None:
            raise InvalidMediaError(f"Unsupported media MIME type: {payload.mime_type}")

        media_type, max_bytes = spec
        if payload.file_size_bytes > max_bytes:
            raise InvalidMediaError(
                f"File size {payload.file_size_bytes} exceeds max {max_bytes}B for {media_type}"
            )

        evidence_id = generate_uuid7()
        ext = norm_mime.split("/")[-1]
        storage_key = f"reports/{report_id}/{evidence_id}.{ext}"
        upload_url = self._signer.create_put_url(
            storage_key=storage_key,
            mime_type=norm_mime,
            expires_in=PRESIGN_TTL_SECONDS,
        )

        self._repo.save(
            EvidenceRecord(
                id=evidence_id,
                report_id=report_id,
                media_type=media_type,
                mime_type=norm_mime,
                file_size_bytes=payload.file_size_bytes,
                storage_key=storage_key,
                scan_status="PENDING",
            )
        )

        return MediaPresignResponse(
            evidence_id=evidence_id,
            storage_key=storage_key,
            upload_url=upload_url,
        )


router = APIRouter(prefix="/reports", tags=["Reports", "Media"])
_PRESIGN_RATE_LIMIT = RateLimitRule(name="media_presign", capacity=20, refill_per_second=0.5)
_REPORTER_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
)
_default_evidence_repo = InMemoryEvidenceRepository()
_default_signer = LocalMockPresignedUrlSigner()


def get_media_presign_service() -> MediaPresignService:
    """Dependency providing MediaPresignService."""
    return MediaPresignService(repo=_default_evidence_repo, signer=_default_signer)


@router.post(
    "/{report_id}/media-presign",
    response_model=MediaPresignResponse,
    status_code=201,
    summary="Generate Presigned Media Upload URL (API-010)",
    dependencies=[Depends(rate_limit_dependency(_PRESIGN_RATE_LIMIT))],
)
async def presign_report_media(
    report_id: uuid.UUID,
    payload: MediaPresignPayload,
    principal: Principal = Depends(_REPORTER_GUARD),  # noqa: B008
    service: MediaPresignService = Depends(get_media_presign_service),  # noqa: B008
) -> MediaPresignResponse:
    """Validate MIME/size and return a short-lived S3 presigned PUT URL."""
    _ = principal
    try:
        return service.create_presigned_upload(report_id=report_id, payload=payload)
    except InvalidMediaError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
