"""
AEGIS Backend - Notification Utils
"""
import uuid
def generate_notification_id() -> str:
    return str(uuid.uuid4())
