"""Unit tests for OTP Auth, Rate Limit, Lockout, and JWT Rotation (TASK-011, TC-001, TC-031)."""

import pytest
from pydantic import ValidationError

from app.modules.auth.schemas import OtpRequestPayload
from app.modules.auth.service import (
    AuthService,
    ConsoleSmsAdapter,
    InMemoryOtpStore,
    InMemoryRefreshTokenStore,
    InMemoryUserAuthRepository,
    InvalidOtpError,
    InvalidTokenError,
    JwtService,
    OtpLockedError,
    OtpRateLimitError,
)


def _build_auth_service() -> tuple[AuthService, ConsoleSmsAdapter, JwtService]:
    sms = ConsoleSmsAdapter()
    jwt_svc = JwtService(secret_key="test-secret-key-at-least-32-bytes-long")
    svc = AuthService(
        otp_store=InMemoryOtpStore(),
        refresh_store=InMemoryRefreshTokenStore(),
        user_repo=InMemoryUserAuthRepository(),
        sms_adapter=sms,
        jwt_service=jwt_svc,
        otp_secret="test-otp-secret",
    )
    return svc, sms, jwt_svc


def test_otp_request_validates_sri_lankan_e164_phone() -> None:
    """Verify phone_e164 validation for +947xxxxxxxx."""
    valid = OtpRequestPayload(phone_e164="+94771234567", lang="si")
    assert valid.identifier == "+94771234567"

    with pytest.raises(ValidationError):
        OtpRequestPayload(phone_e164="0771234567")


def test_otp_verify_issues_jwt_and_rotates_refresh_token() -> None:
    """Verify TC-001: OTP verify returns JWT pair; refresh rotates and invalidates old token."""
    svc, sms, jwt_svc = _build_auth_service()

    code = svc.request_otp(identifier="+94771234567", channel="sms", lang="ta", now=1000.0)
    assert len(sms.sent_messages) == 1
    assert sms.sent_messages[0] == ("+94771234567", code, "ta")

    tokens = svc.verify_otp(identifier="+94771234567", otp_code=code, lang="ta", now=1010.0)
    assert tokens.user.roles == ["ROLE-02"]
    assert tokens.user.preferred_lang == "ta"

    access_claims = jwt_svc.decode_token(tokens.access_token, expected_type="access")
    assert access_claims["roles"] == ["ROLE-02"]

    rotated = svc.refresh_tokens(tokens.refresh_token)
    assert rotated.refresh_token != tokens.refresh_token

    # Reusing the old refresh token must fail
    with pytest.raises(InvalidTokenError):
        svc.refresh_tokens(tokens.refresh_token)

    # Logout revokes the active refresh token
    svc.logout(rotated.refresh_token)
    with pytest.raises(InvalidTokenError):
        svc.refresh_tokens(rotated.refresh_token)


def test_otp_locks_out_after_5_failed_attempts() -> None:
    """Verify TC-001: 5 wrong OTP attempts trigger 15-minute lockout (423)."""
    svc, _, _ = _build_auth_service()
    code = svc.request_otp(identifier="+94711112222", channel="sms", lang="en", now=2000.0)
    wrong = "000000" if code != "000000" else "999999"

    for _ in range(4):
        with pytest.raises(InvalidOtpError):
            svc.verify_otp(identifier="+94711112222", otp_code=wrong, lang="en", now=2010.0)

    with pytest.raises(OtpLockedError):
        svc.verify_otp(identifier="+94711112222", otp_code=wrong, lang="en", now=2015.0)

    # Even the valid code is blocked during the 15-minute lockout
    with pytest.raises(OtpLockedError):
        svc.verify_otp(identifier="+94711112222", otp_code=code, lang="en", now=2100.0)


def test_otp_request_rate_limits_after_3_attempts_per_15_minutes() -> None:
    """Verify TC-031: max 3 OTP requests per 15 minutes per identifier."""
    svc, _, _ = _build_auth_service()
    for i in range(3):
        svc.request_otp(identifier="user@example.com", channel="email", lang="en", now=3000.0 + i)

    with pytest.raises(OtpRateLimitError):
        svc.request_otp(identifier="user@example.com", channel="email", lang="en", now=3010.0)

    # Allowed again after 15 minutes (900s)
    svc.request_otp(identifier="user@example.com", channel="email", lang="en", now=3905.0)
