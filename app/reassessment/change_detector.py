"""
AEGIS Backend - Change Detection Service
"""
from typing import List, Dict, Any
from app.reassessment.schemas import PlanChange
from app.reassessment.constants import ChangeTriggers

class ChangeDetectionService:
    def detect_changes(self, current_state: Dict[str, Any], new_events: List[Dict[str, Any]]) -> List[PlanChange]:
        """Detects meaningful changes between current state and incoming events."""
        changes = []
        for event in new_events:
            event_type = event.get("type")
            if event_type == "SHELTER_UPDATE" and event.get("status") == "Closed":
                changes.append(PlanChange(
                    trigger_event=ChangeTriggers.SHELTER_CLOSED,
                    description=f"Shelter {event.get('shelter_id')} unexpectedly closed.",
                    severity="Critical",
                    affected_shelter_id=event.get("shelter_id")
                ))
            elif event_type == "ROUTE_UPDATE" and event.get("status") == "Blocked":
                changes.append(PlanChange(
                    trigger_event=ChangeTriggers.ROUTE_BLOCKED,
                    description="Primary route blocked by landslide.",
                    severity="High"
                ))
        return changes
