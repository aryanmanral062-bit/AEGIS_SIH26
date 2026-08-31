"""
AEGIS Backend - Notification Dispatcher
"""
import logging
from typing import List
from app.notifications.constants import Channel
from app.notifications.providers.email import MockEmailProvider
from app.notifications.providers.sms import MockSMSProvider
from app.notifications.providers.webhook import MockWebhookProvider

logger = logging.getLogger(__name__)

class NotificationDispatcher:
    def __init__(self):
        self.providers = {
            Channel.EMAIL: MockEmailProvider(),
            Channel.SMS: MockSMSProvider(),
            Channel.WEBHOOK: MockWebhookProvider()
        }

    async def dispatch(self, channels: List[str], recipient: str, subject: str, message: str) -> bool:
        """Dispatches notification to all requested channels. Mocks retry logic."""
        success = True
        for channel in channels:
            provider = self.providers.get(channel)
            if provider:
                try:
                    result = await provider.send(recipient, subject, message)
                    if not result: success = False
                except Exception as e:
                    logger.error(f"Dispatch failed for {channel}: {e}")
                    success = False
        return success
