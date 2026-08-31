"""
AEGIS Backend - Notification Schemas
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from app.notifications.utils import generate_notification_id

class NotificationPayload(BaseModel):
    event_type: str
    recipient: str
    channels: List[str]
    variables: Dict[str, Any] = {}

class NotificationRecord(BaseModel):
    id: str = Field(default_factory=generate_notification_id, alias="_id")
    event_type: str
    recipient: str
    channels: List[str]
    subject: str
    message: str
    status: str
    retry_count: int = 0
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
