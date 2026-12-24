"""OTP Authentication, Rate Limiting, Lockout, and JWT Service (TASK-011, SEC-002)."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol

import jwt

from app.modules.auth.schemas import AuthUserSummary, TokenPairResponse

OTP_TTL_SECONDS = 300
OTP_MAX_REQUESTS_PER_WINDOW = 3
OTP_RATE_WINDOW_SECONDS = 900
OTP_MAX_VERIFY_ATTEMPTS = 5
OTP_LOCKOUT_SECONDS = 900


class AuthError(Exception):
    """Base authentication error with HTTP status code."""

    def __init__(self, detail: str, status_code: int = 400) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


class OtpRateLimitError(AuthError):
    """Raised when OTP request exceeds 3 requests / 15 min (SEC-002)."""

    def __init__(self) -> None:
        super().__init__("Too many OTP requests. Please try again in 15 minutes.", status_code=429)


class OtpLockedError(AuthError):
    """Raised when identifier is locked after 5 failed OTP attempts (TC-001)."""

    def __init__(self) -> None:
        super().__init__(
            "Account locked for 15 minutes due to failed OTP attempts.", status_code=423
        )


class InvalidOtpError(AuthError):
    """Raised when OTP is expired or incorrect."""

    def __init__(self) -> None:
        super().__init__("Invalid or expired OTP code.", status_code=401)


class InvalidTokenError(AuthError):
    """Raised when JWT access/refresh token is invalid, expired, or revoked."""

    def __init__(self, detail: str = "Invalid or expired token.") -> None:
        super().__init__(detail, status_code=401)


class SmsGatewayAdapter(Protocol):
    """Pluggable Sri Lankan SMS gateway interface (INTEGRATION_ARCHITECTURE.md)."""

    def send_otp(self, phone_e164: str, code: str, lang: str) -> None:
        """Deliver OTP code via SMS."""
        ...


class ConsoleSmsAdapter:
    """Development/test OTP adapter capturing messages and printing them to the terminal."""

    def __init__(self) -> None:
        self.sent_messages: list[tuple[str, str, str]] = []

    def send_otp(self, phone_e164: str, code: str, lang: str) -> None:
        self.sent_messages.append((phone_e164, code, lang))
        print(
            f"\n[ApePura DEV OTP] Recipient: {phone_e164} | Code: {code} | Lang: {lang}\n",
            flush=True,
        )


@dataclass
class _OtpEntry:
    otp_hash: str
    expires_at: float
    failed_attempts: int = 0


@dataclass
class InMemoryOtpStore:
    """In-memory OTP, rate-limit, and lockout store mirroring Redis TTL semantics."""

    _otps: dict[str, _OtpEntry] = field(default_factory=dict)
    _request_timestamps: dict[str, list[float]] = field(default_factory=dict)
    _locked_until: dict[str, float] = field(default_factory=dict)

    def check_and_record_request(self, identifier: str, now: float | None = None) -> None:
        """Enforce max 3 OTP requests per 15 minutes per identifier."""
        ts = now if now is not None else time.time()
        window_start = ts - OTP_RATE_WINDOW_SECONDS
        recent = [t for t in self._request_timestamps.get(identifier, []) if t > window_start]
        if len(recent) >= OTP_MAX_REQUESTS_PER_WINDOW:
            self._request_timestamps[identifier] = recent
            raise OtpRateLimitError()
        recent.append(ts)
        self._request_timestamps[identifier] = recent

    def save_otp(self, identifier: str, otp_hash: str, now: float | None = None) -> None:
        """Store hashed OTP with 5-minute TTL."""
        ts = now if now is not None else time.time()
        self._otps[identifier] = _OtpEntry(otp_hash=otp_hash, expires_at=ts + OTP_TTL_SECONDS)

    def verify_and_consume(self, identifier: str, otp_hash: str, now: float | None = None) -> None:
        """Verify OTP hash; lock for 15 minutes after 5 failed attempts."""
        ts = now if now is not None else time.time()
        lock_exp = self._locked_until.get(identifier, 0.0)
        if lock_exp > ts:
            raise OtpLockedError()

        entry = self._otps.get(identifier)
        if entry is None or entry.expires_at < ts:
            raise InvalidOtpError()

        if not hmac.compare_digest(entry.otp_hash, otp_hash):
            entry.failed_attempts += 1
            if entry.failed_attempts >= OTP_MAX_VERIFY_ATTEMPTS:
                self._locked_until[identifier] = ts + OTP_LOCKOUT_SECONDS
                self._otps.pop(identifier, None)
                raise OtpLockedError()
            raise InvalidOtpError()

        self._otps.pop(identifier, None)
        self._locked_until.pop(identifier, None)


@dataclass
class InMemoryRefreshTokenStore:
    """Tracks active refresh token JTIs for rotation and logout revocation."""

    _active_jtis: dict[str, uuid.UUID] = field(default_factory=dict)

    def register(self, jti: str, user_id: uuid.UUID) -> None:
        self._active_jtis[jti] = user_id

    def consume(self, jti: str) -> uuid.UUID | None:
        return self._active_jtis.pop(jti, None)

    def revoke(self, jti: str) -> None:
        self._active_jtis.pop(jti, None)


@dataclass
class InMemoryUserAuthRepository:
    """In-memory user directory for OTP login without requiring PostgreSQL."""

    _users_by_identifier: dict[str, AuthUserSummary] = field(default_factory=dict)
    _users_by_id: dict[uuid.UUID, AuthUserSummary] = field(default_factory=dict)

    def get_or_create_citizen(self, identifier: str, lang: str) -> AuthUserSummary:
        key = identifier.lower()
        existing = self._users_by_identifier.get(key)
        if existing:
            return existing
        user = AuthUserSummary(
            id=uuid.uuid4(),
            preferred_lang=lang,
            roles=["ROLE-02"],
            organization_id=None,
        )
        self._users_by_identifier[key] = user
        self._users_by_id[user.id] = user
        return user

    def get_by_id(self, user_id: uuid.UUID) -> AuthUserSummary | None:
        return self._users_by_id.get(user_id)


class JwtService:
    """Issues and verifies short-lived access JWTs and rotating refresh JWTs."""

    def __init__(
        self,
        *,
        secret_key: str,
        algorithm: str = "HS256",
        access_expire_minutes: int = 15,
        refresh_expire_days: int = 30,
    ) -> None:
        self._secret = secret_key
        self._algorithm = algorithm
        self._access_ttl = access_expire_minutes * 60
        self._refresh_ttl = refresh_expire_days * 86400

    def create_access_token(self, user: AuthUserSummary) -> str:
        now = int(time.time())
        payload: dict[str, Any] = {
            "sub": str(user.id),
            "token_type": "access",
            "roles": user.roles,
            "org_id": str(user.organization_id) if user.organization_id else None,
            "iat": now,
            "exp": now + self._access_ttl,
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def create_refresh_token(self, user: AuthUserSummary) -> tuple[str, str]:
        now = int(time.time())
        jti = str(uuid.uuid4())
        payload: dict[str, Any] = {
            "sub": str(user.id),
            "jti": jti,
            "token_type": "refresh",
            "iat": now,
            "exp": now + self._refresh_ttl,
        }
        token = jwt.encode(payload, self._secret, algorithm=self._algorithm)
        return token, jti

    def decode_token(self, token: str, expected_type: str) -> dict[str, Any]:
        try:
            payload: dict[str, Any] = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.PyJWTError as exc:
            raise InvalidTokenError() from exc
        if payload.get("token_type") != expected_type:
            raise InvalidTokenError(f"Expected {expected_type} token.")
        return payload


def hash_otp(identifier: str, code: str, secret: str) -> str:
    """Compute keyed SHA-256 hash of OTP code (never store plaintext OTPs)."""
    msg = f"{identifier.lower()}:{code}".encode()
    return hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()


class AuthService:
    """Orchestrates OTP issuance, verification, JWT rotation, and logout."""

    def __init__(
        self,
        *,
        otp_store: InMemoryOtpStore,
        refresh_store: InMemoryRefreshTokenStore,
        user_repo: InMemoryUserAuthRepository,
        sms_adapter: SmsGatewayAdapter,
        jwt_service: JwtService,
        otp_secret: str,
    ) -> None:
        self._otp_store = otp_store
        self._refresh_store = refresh_store
        self._user_repo = user_repo
        self._sms = sms_adapter
        self._jwt = jwt_service
        self._otp_secret = otp_secret

    def request_otp(
        self, *, identifier: str, channel: str, lang: str, now: float | None = None
    ) -> str:
        """Generate 6-digit OTP, enforce rate limit, and dispatch via channel."""
        norm_id = identifier.lower()
        self._otp_store.check_and_record_request(norm_id, now=now)
        code = f"{secrets.randbelow(1_000_000):06d}"
        self._otp_store.save_otp(norm_id, hash_otp(norm_id, code, self._otp_secret), now=now)
        if channel in {"sms", "email"}:
            self._sms.send_otp(norm_id, code, lang)
        return code

    def verify_otp(
        self, *, identifier: str, otp_code: str, lang: str, now: float | None = None
    ) -> TokenPairResponse:
        """Verify OTP, issue access + rotating refresh tokens."""
        norm_id = identifier.lower()
        self._otp_store.verify_and_consume(
            norm_id, hash_otp(norm_id, otp_code, self._otp_secret), now=now
        )
        user = self._user_repo.get_or_create_citizen(norm_id, lang)
        return self._issue_pair(user)

    def refresh_tokens(self, refresh_token: str) -> TokenPairResponse:
        """Rotate refresh token and issue a fresh token pair."""
        payload = self._jwt.decode_token(refresh_token, expected_type="refresh")
        jti = str(payload.get("jti", ""))
        user_id = self._refresh_store.consume(jti)
        if user_id is None:
            raise InvalidTokenError("Refresh token has been revoked or already used.")
        user = self._user_repo.get_by_id(user_id)
        if user is None:
            raise InvalidTokenError("User account not found.")
        return self._issue_pair(user)

    def logout(self, refresh_token: str) -> None:
        """Revoke refresh token JTI on logout (API-004)."""
        payload = self._jwt.decode_token(refresh_token, expected_type="refresh")
        jti = str(payload.get("jti", ""))
        self._refresh_store.revoke(jti)

    def _issue_pair(self, user: AuthUserSummary) -> TokenPairResponse:
        access = self._jwt.create_access_token(user)
        refresh, jti = self._jwt.create_refresh_token(user)
        self._refresh_store.register(jti, user.id)
        return TokenPairResponse(
            access_token=access,
            refresh_token=refresh,
            expires_in=self._jwt._access_ttl,
            user=user,
        )


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Hash a password using salted scrypt (no external dependency required)."""
    raw_salt = salt if salt is not None else secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=raw_salt, n=16384, r=8, p=1, dklen=32)
    return f"{raw_salt.hex()}:{derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored salt:hash scrypt string."""
    try:
        salt_hex, expected_hex = stored_hash.split(":", 1)
        raw_salt = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    candidate = hash_password(password, salt=raw_salt).split(":", 1)[1]
    return hmac.compare_digest(candidate, expected_hex)


@dataclass
class InMemoryPasswordStore:
    """Stores salted password hashes and profile names by normalized email."""

    _hashes: dict[str, str] = field(default_factory=dict)
    _names: dict[str, str] = field(default_factory=dict)
    _phones: dict[str, str] = field(default_factory=dict)

    def set_credentials(
        self,
        *,
        email: str,
        password: str,
        full_name: str | None = None,
        phone: str | None = None,
    ) -> None:
        key = email.strip().lower()
        self._hashes[key] = hash_password(password)
        if full_name:
            self._names[key] = full_name.strip()
        if phone:
            self._phones[key] = phone.strip()

    def verify_credentials(self, *, email: str, password: str) -> bool:
        key = email.strip().lower()
        stored = self._hashes.get(key)
        if not stored:
            return False
        return verify_password(password, stored)

    def get_name(self, email: str) -> str | None:
        return self._names.get(email.strip().lower())
