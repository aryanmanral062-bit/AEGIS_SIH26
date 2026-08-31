"""
AEGIS Backend - Mock SMS Provider
"""
import logging
from app.notifications.providers.base import BaseProvider
logger = logging.getLogger(__name__)

class MockSMSProvider(BaseProvider):
    async def send(self, recipient: str, subject: str, message: str) -> bool:
        logger.info(f"[MOCK SMS] To: {recipient} | Msg: {message}")
        return True
