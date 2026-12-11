"""Media Security Worker: Magic Bytes, Malware Scan & EXIF Stripping (TASK-018, SEC-014)."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from typing import Literal, Protocol

_EICAR_SIGNATURE = b"EICAR-STANDARD-ANTIVIRUS-TEST-FILE"


@dataclass(frozen=True)
class ScanOutcome:
    """Result of scanning and sanitizing an uploaded media object."""

    evidence_id: uuid.UUID
    scan_status: Literal["CLEAN", "QUARANTINED"]
    reason: str | None = None
    sha256_hash: str | None = None
    sanitized_bytes: bytes | None = None


class MalwareScanner(Protocol):
    """Antivirus scanner interface (ClamAV clamd in production)."""

    def is_infected(self, data: bytes) -> bool:
        """Return True if malware signature is detected."""
        ...


class EicarSignatureScanner:
    """In-process scanner detecting EICAR test payloads for unit/CI testing."""

    def is_infected(self, data: bytes) -> bool:
        return _EICAR_SIGNATURE in data


def detect_mime_from_magic_bytes(data: bytes) -> str | None:
    """Inspect leading magic bytes to identify true file format (THREAT-003)."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if len(data) >= 12 and data[4:8] == b"ftyp":
        return "video/mp4"
    if data.startswith(b"OggS"):
        return "audio/ogg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "audio/wav"
    if data.startswith(b"ID3") or data.startswith(b"\xff\xfb"):
        return "audio/mpeg"
    return None


def strip_jpeg_exif_segments(data: bytes) -> bytes:
    """Remove JPEG APP1 (EXIF/XMP) and APP13 (IPTC) metadata segments (TC-024, ADR-010)."""
    if not data.startswith(b"\xff\xd8"):
        return data

    out = bytearray(b"\xff\xd8")
    idx = 2
    length = len(data)

    while idx < length:
        if data[idx] != 0xFF:
            out.extend(data[idx:])
            break
        if idx + 1 >= length:
            out.extend(data[idx:])
            break
        marker = data[idx + 1]
        # Start of Scan (0xDA) or End of Image (0xD9): copy remainder verbatim
        if marker in (0xDA, 0xD9):
            out.extend(data[idx:])
            break
        # Standalone markers (RST0..RST7, TEM)
        if marker == 0x00 or (0xD0 <= marker <= 0xD7):
            out.extend(data[idx : idx + 2])
            idx += 2
            continue
        if idx + 4 > length:
            out.extend(data[idx:])
            break
        seg_len = int.from_bytes(data[idx + 2 : idx + 4], "big")
        seg_end = idx + 2 + seg_len
        # Strip APP1 (0xE1 EXIF/XMP) and APP13 (0xED IPTC)
        if marker not in (0xE1, 0xED):
            out.extend(data[idx:seg_end])
        idx = seg_end

    return bytes(out)


class MediaScannerWorker:
    """Validates uploaded S3 objects, strips EXIF PII, and sets CLEAN/QUARANTINED."""

    def __init__(self, scanner: MalwareScanner | None = None) -> None:
        self._scanner = scanner or EicarSignatureScanner()

    def process_object(
        self,
        *,
        evidence_id: uuid.UUID,
        declared_mime: str,
        raw_bytes: bytes,
    ) -> ScanOutcome:
        """Scan raw_bytes and return CLEAN (sanitized) or QUARANTINED outcome."""
        if self._scanner.is_infected(raw_bytes):
            return ScanOutcome(
                evidence_id=evidence_id,
                scan_status="QUARANTINED",
                reason="Malware signature detected",
            )

        detected = detect_mime_from_magic_bytes(raw_bytes)
        if detected is None or detected != declared_mime.strip().lower():
            return ScanOutcome(
                evidence_id=evidence_id,
                scan_status="QUARANTINED",
                reason=f"Magic-byte MIME mismatch (declared={declared_mime}, detected={detected})",
            )

        sanitized = strip_jpeg_exif_segments(raw_bytes) if detected == "image/jpeg" else raw_bytes
        digest = hashlib.sha256(sanitized).hexdigest()

        return ScanOutcome(
            evidence_id=evidence_id,
            scan_status="CLEAN",
            sha256_hash=digest,
            sanitized_bytes=sanitized,
        )
