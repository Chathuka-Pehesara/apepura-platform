"""Unit tests for User Profile, Privacy Preferences & Localization (TASK-013, TC-040)."""

import uuid

import pytest
from pydantic import ValidationError

from app.core.rbac import Principal, RoleCode
from app.modules.auth.profile import (
    InMemoryUserProfileStore,
    PrivacySettings,
    UserPreferencesUpdate,
    get_localized_message,
)


def test_profile_preferences_persist_and_localize_responses() -> None:
    """Verify API-005/006 preferences persist and localize messages in si/ta/en."""
    store = InMemoryUserProfileStore()
    principal = Principal(
        user_id=uuid.uuid4(),
        roles=frozenset({RoleCode.CITIZEN}),
    )

    initial = store.get_or_init(principal)
    assert initial.preferred_lang == "en"
    assert initial.privacy_settings.hide_exact_location is True

    updated = store.update_preferences(
        principal,
        UserPreferencesUpdate(
            preferred_lang="si",
            display_name="Kasun",
            privacy_settings=PrivacySettings(
                hide_exact_location=True,
                allow_authority_followup_contact=True,
                push_notifications_enabled=True,
                sms_notifications_enabled=False,
            ),
        ),
    )
    assert updated.preferred_lang == "si"
    assert updated.display_name == "Kasun"
    assert updated.privacy_settings.allow_authority_followup_contact is True
    assert updated.privacy_settings.sms_notifications_enabled is False
    assert updated.message == get_localized_message("preferences_updated", "si")

    reloaded = store.get_or_init(principal)
    assert reloaded.preferred_lang == "si"
    assert reloaded.display_name == "Kasun"


def test_invalid_language_rejected_and_all_three_locales_non_empty() -> None:
    """Verify TC-040: si/ta/en locales resolve cleanly and invalid locales fail validation."""
    for lang in ("en", "si", "ta"):
        msg = get_localized_message("preferences_updated", lang)
        assert isinstance(msg, str) and len(msg) > 0

    with pytest.raises(ValidationError):
        UserPreferencesUpdate(preferred_lang="fr")  # type: ignore[arg-type]
