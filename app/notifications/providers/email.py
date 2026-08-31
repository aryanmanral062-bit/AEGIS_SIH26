"""
AEGIS Backend - Mock Email Provider
"""
import logging
from app.notifications.providers.base import BaseProvider
logger = logging.getLogger(__name__)

class MockEmailProvider(BaseProvider):
    async def send(self, recipient: str, subject: str, message: str) -> bool:
        logger.info(f"[MOCK EMAIL] To: {recipient} | Subj: {subject} | Msg: {message}")
        return True
