"""Unit tests for Media Security Worker (TASK-018, TC-023, TC-024)."""

import uuid

from app.workers.media_scanner import MediaScannerWorker


def test_eicar_and_spoofed_mime_are_quarantined() -> None:
    """Verify TC-023: EICAR malware and spoofed executable bytes are QUARANTINED."""
    worker = MediaScannerWorker()
    ev_id = uuid.uuid4()

    eicar = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
    res_malware = worker.process_object(
        evidence_id=ev_id,
        declared_mime="image/jpeg",
        raw_bytes=eicar,
    )
    assert res_malware.scan_status == "QUARANTINED"
    assert res_malware.sanitized_bytes is None

    res_spoof = worker.process_object(
        evidence_id=ev_id,
        declared_mime="image/jpeg",
        raw_bytes=b"MZ\x90\x00ThisIsAnExecutable",
    )
    assert res_spoof.scan_status == "QUARANTINED"


def test_jpeg_exif_app1_segment_is_stripped_and_marked_clean() -> None:
    """Verify TC-024: JPEG APP1 EXIF/camera serial metadata is stripped cleanly."""
    worker = MediaScannerWorker()
    ev_id = uuid.uuid4()

    exif_payload = b"Exif\x00\x00CameraSerial123456"
    app1_len = (len(exif_payload) + 2).to_bytes(2, "big")
    app1_segment = b"\xff\xe1" + app1_len + exif_payload
    fake_jpeg = b"\xff\xd8" + app1_segment + b"\xff\xda\x00\x08pixeldata\xff\xd9"

    res = worker.process_object(
        evidence_id=ev_id,
        declared_mime="image/jpeg",
        raw_bytes=fake_jpeg,
    )

    assert res.scan_status == "CLEAN"
    assert res.sha256_hash is not None
    assert res.sanitized_bytes is not None
    assert b"CameraSerial123456" not in res.sanitized_bytes
    assert b"pixeldata" in res.sanitized_bytes
