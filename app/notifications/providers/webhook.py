"""
AEGIS Backend - Mock Webhook Provider
"""
import logging
from app.notifications.providers.base import BaseProvider
logger = logging.getLogger(__name__)

class MockWebhookProvider(BaseProvider):
    async def send(self, recipient: str, subject: str, message: str) -> bool:
        logger.info(f"[MOCK WEBHOOK] POST to {recipient} | Payload: {subject}")
        return True
