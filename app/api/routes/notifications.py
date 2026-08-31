"""
AEGIS Backend - Notification API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends
from app.schemas.response import ServiceResponse
from app.notifications.schemas import NotificationPayload
from app.api.dependencies.notifications import get_notification_service
from app.notifications.service import NotificationService

router = APIRouter(prefix="/notifications", tags=["Notification Engine"])

@router.post("/send", response_model=ServiceResponse[Any])
async def send_notification(
    payload: NotificationPayload,
    service: NotificationService = Depends(get_notification_service)
):
    """Dispatches a notification using configured mock providers."""
    return await service.send_notification(payload)

@router.get("/history", response_model=ServiceResponse[List[Any]])
async def get_notification_history(
    service: NotificationService = Depends(get_notification_service)
):
    """Retrieves all sent notifications from MongoDB."""
    return await service.get_history()
