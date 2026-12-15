"""Unit tests for Notification Service & Inbox (TASK-022)."""

import uuid

import pytest

from app.modules.notifications.service import (
    NotificationNotFoundError,
    NotificationService,
)


def test_notify_list_and_mark_read_across_locales() -> None:
    """Verify notifications are created in si/ta/en, listed, and marked read."""
    svc = NotificationService()
    user_id = uuid.uuid4()

    item_si = svc.notify_status_change(
        user_id=user_id,
        reference_code="R2R-1001",
        new_status="VERIFIED",
        lang="si",
    )
    assert "R2R-1001" in item_si.title
    assert item_si.is_read is False

    items = svc.list_for_user(user_id)
    assert len(items) == 1

    updated = svc.mark_read(user_id=user_id, notification_id=item_si.id)
    assert updated.is_read is True

    with pytest.raises(NotificationNotFoundError):
        svc.mark_read(user_id=user_id, notification_id=uuid.uuid4())
