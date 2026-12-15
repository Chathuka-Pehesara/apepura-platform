"""Notification Service & In-App Inbox (TASK-022, API-036, API-037, FR-007)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel

from app.core.database import generate_uuid7

NotificationChannel = Literal["PUSH", "SMS", "EMAIL", "IN_APP"]

_STATUS_TEMPLATES: dict[str, dict[str, str]] = {
    "en": {
        "title": "Incident {ref} updated",
        "body": "Status changed to {status}.",
    },
    "si": {
        "title": "සිදුවීම {ref} යාවත්කාලීන විය",
        "body": "තත්ත්වය {status} ලෙස වෙනස් විය.",
    },
    "ta": {
        "title": "நிகழ்வு {ref} புதுப்பிக்கப்பட்டது",
        "body": "நிலை {status} ஆக மாற்றப்பட்டது.",
    },
}


class NotificationNotFoundError(LookupError):
    """Raised when notification_id is not found for user."""


class NotificationItem(BaseModel):
    """In-app notification record matching DB-024."""

    id: uuid.UUID
    user_id: uuid.UUID
    channel: NotificationChannel = "IN_APP"
    title: str
    body: str
    is_read: bool = False
    created_at: datetime


@dataclass
class NotificationService:
    """Dispatches localized notifications and manages user inbox."""

    _inbox: dict[uuid.UUID, list[NotificationItem]] = field(default_factory=dict)

    def notify_status_change(
        self,
        *,
        user_id: uuid.UUID,
        reference_code: str,
        new_status: str,
        lang: str = "en",
        channel: NotificationChannel = "IN_APP",
    ) -> NotificationItem:
        """Create and queue a localized status-change notification."""
        tpl = _STATUS_TEMPLATES.get(lang, _STATUS_TEMPLATES["en"])
        item = NotificationItem(
            id=generate_uuid7(),
            user_id=user_id,
            channel=channel,
            title=tpl["title"].format(ref=reference_code),
            body=tpl["body"].format(status=new_status),
            is_read=False,
            created_at=datetime.now(UTC),
        )
        self._inbox.setdefault(user_id, []).insert(0, item)
        return item

    def list_for_user(self, user_id: uuid.UUID) -> list[NotificationItem]:
        """Return notifications for user_id newest-first (API-036)."""
        return list(self._inbox.get(user_id, []))

    def mark_read(self, *, user_id: uuid.UUID, notification_id: uuid.UUID) -> NotificationItem:
        """Mark a notification as read (API-037)."""
        for item in self._inbox.get(user_id, []):
            if item.id == notification_id:
                item.is_read = True
                return item
        raise NotificationNotFoundError(f"Notification {notification_id} not found.")
