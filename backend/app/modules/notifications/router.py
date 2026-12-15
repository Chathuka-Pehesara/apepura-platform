"""FastAPI router for Notifications Inbox (API-036, API-037)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.core.rbac import Principal, get_current_principal
from app.modules.notifications.service import (
    NotificationItem,
    NotificationNotFoundError,
    NotificationService,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])
_default_notification_service = NotificationService()


def get_notification_service() -> NotificationService:
    """Dependency providing NotificationService."""
    return _default_notification_service


@router.get(
    "",
    response_model=list[NotificationItem],
    summary="List User Notifications (API-036)",
)
async def list_notifications(
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    service: NotificationService = Depends(get_notification_service),  # noqa: B008
) -> list[NotificationItem]:
    """Return in-app notifications for the authenticated user."""
    assert principal.user_id is not None
    return service.list_for_user(principal.user_id)


@router.patch(
    "/{notification_id}/read",
    response_model=NotificationItem,
    summary="Mark Notification Read (API-037)",
)
async def mark_notification_read(
    notification_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    service: NotificationService = Depends(get_notification_service),  # noqa: B008
) -> NotificationItem:
    """Mark a notification as read."""
    assert principal.user_id is not None
    try:
        return service.mark_read(user_id=principal.user_id, notification_id=notification_id)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
