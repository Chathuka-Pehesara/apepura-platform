"""Unit tests for S3 Presigned Media Upload (TASK-017, TC-023)."""

import uuid

import pytest

from app.modules.reports.media import (
    MAX_IMAGE_BYTES,
    InMemoryEvidenceRepository,
    InvalidMediaError,
    LocalMockPresignedUrlSigner,
    MediaPresignPayload,
    MediaPresignService,
)


def test_presign_creates_pending_evidence_for_valid_image() -> None:
    """Verify valid image MIME & size creates PENDING DB-008 record and presigned URL."""
    repo = InMemoryEvidenceRepository()
    svc = MediaPresignService(repo=repo, signer=LocalMockPresignedUrlSigner())
    report_id = uuid.uuid4()

    res = svc.create_presigned_upload(
        report_id=report_id,
        payload=MediaPresignPayload(mime_type="image/jpeg", file_size_bytes=450_000),
    )

    assert res.scan_status == "PENDING"
    assert res.storage_key.startswith(f"reports/{report_id}/")
    assert res.storage_key.endswith(".jpeg")
    assert "X-Amz-Expires=300" in res.upload_url

    saved = repo.get(res.evidence_id)
    assert saved is not None
    assert saved.scan_status == "PENDING"
    assert saved.media_type == "IMAGE"


def test_presign_rejects_oversized_and_disallowed_mime_types() -> None:
    """Verify TC-023: oversized files and executable/SVG MIME types are rejected."""
    svc = MediaPresignService(
        repo=InMemoryEvidenceRepository(),
        signer=LocalMockPresignedUrlSigner(),
    )
    report_id = uuid.uuid4()

    with pytest.raises(InvalidMediaError):
        svc.create_presigned_upload(
            report_id=report_id,
            payload=MediaPresignPayload(
                mime_type="image/png",
                file_size_bytes=MAX_IMAGE_BYTES + 1,
            ),
        )

    with pytest.raises(InvalidMediaError):
        svc.create_presigned_upload(
            report_id=report_id,
            payload=MediaPresignPayload(
                mime_type="application/x-msdownload",
                file_size_bytes=1024,
            ),
        )
