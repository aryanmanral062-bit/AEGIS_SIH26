"""
AEGIS Backend - Notification Service
"""
import logging
from typing import Any, List
from app.notifications.schemas import NotificationPayload, NotificationRecord
from app.notifications.templates import render_template
from app.notifications.dispatcher import NotificationDispatcher
from app.notifications.constants import DeliveryStatus
from app.database.repositories.notification_repository import NotificationRepository
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self, repository: NotificationRepository):
        self._repo = repository
        self.dispatcher = NotificationDispatcher()

    async def send_notification(self, payload: NotificationPayload) -> ServiceResponse[Any]:
        logger.info(f"Preparing notification for event {payload.event_type}")
        
        subject, message = render_template(payload.event_type, payload.variables)
        
        record = NotificationRecord(
            event_type=payload.event_type,
            recipient=payload.recipient,
            channels=payload.channels,
            subject=subject,
            message=message,
            status=DeliveryStatus.PENDING
        )
        
        # Dispatch
        success = await self.dispatcher.dispatch(payload.channels, payload.recipient, subject, message)
        record.status = DeliveryStatus.DELIVERED if success else DeliveryStatus.FAILED
        
        doc = record.model_dump(exclude_none=True)
        await self._repo.insert_one(doc)
        doc["_id"] = str(doc["_id"])
        
        return ServiceResponse.ok("Notification dispatched.", data=doc)

    async def get_history(self) -> ServiceResponse[List[Any]]:
        docs = await self._repo.get_history()
        for d in docs: d["_id"] = str(d["_id"])
        return ServiceResponse.ok("Notification history retrieved.", data=docs)
