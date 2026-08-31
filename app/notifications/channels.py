"""
AEGIS Backend - Notification Channels
"""
from app.notifications.constants import Channel
SUPPORTED_CHANNELS = [Channel.EMAIL, Channel.SMS, Channel.WEBHOOK]
