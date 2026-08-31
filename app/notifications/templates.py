"""
AEGIS Backend - Notification Templates
"""
from typing import Dict, Any, Tuple
from app.notifications.constants import NotificationEvent

def render_template(event_type: str, variables: Dict[str, Any]) -> Tuple[str, str]:
    """Returns (Subject, Message) based on event type."""
    if event_type == NotificationEvent.RED_ALERT:
        return ("URGENT: Red Alert", f"Red Alert declared for {variables.get('district')}.")
    elif event_type == NotificationEvent.SHELTER_FULL:
        return ("Shelter Capacity Warning", f"Shelter {variables.get('shelter')} is FULL.")
    elif event_type == NotificationEvent.APPROVAL_REQUIRED:
        return ("Action Required: Plan Approval", f"Plan {variables.get('plan_id')} requires review.")
    return ("AEGIS Notification", "System notification received.")
