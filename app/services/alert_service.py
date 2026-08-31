"""
AEGIS Backend - Alert Service
=============================
Handles business logic for creating, filtering, and deactivating alerts.
"""
import logging
from typing import List, Optional, Any
from datetime import datetime, timezone

from app.database.repositories.alert_repository import AlertRepository
from app.models.alert import AlertModel
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)


class AlertService:
    """Service layer for handling disaster alerts."""

    def __init__(self, repository: AlertRepository):
        self._repo = repository

    async def create_alert(self, alert: AlertModel) -> ServiceResponse[Any]:
        """Create a new alert in the database."""
        try:
            logger.info(f"Creating new {alert.severity} alert for {alert.state} - {alert.district}")
            
            # Avoid duplicate active alerts for the same district and type
            existing = await self._repo.collection.find_one({
                "state": alert.state,
                "district": alert.district,
                "disaster_type": alert.disaster_type,
                "active": True
            })
            
            if existing:
                logger.warning(f"Active alert already exists for {alert.district}. Skipping creation.")
                return ServiceResponse.fail("An active alert of this type already exists for this district.")

            doc = alert.model_dump(exclude_none=True)
            result_id = await self._repo.insert_one(doc)
            
            if not result_id:
                return ServiceResponse.fail("Failed to create alert.")
                
            return ServiceResponse.ok("Alert created successfully.", data={"id": str(result_id)})
        except Exception as e:
            logger.exception("Exception while creating alert.")
            return ServiceResponse.fail(f"Internal error: {str(e)}")

    async def get_active_alerts(self, limit: int = 100) -> ServiceResponse[List[Any]]:
        """Retrieve all currently active alerts."""
        try:
            logger.info("Retrieving active alerts.")
            records = await self._repo.find_active_alerts(limit=limit)
            
            for r in records:
                r["_id"] = str(r["_id"])
                
            return ServiceResponse.ok(f"Retrieved {len(records)} active alerts.", data=records)
        except Exception as e:
            logger.exception("Exception retrieving active alerts.")
            return ServiceResponse.fail("Database error.")

    async def get_alerts_by_state(self, state: str, active_only: bool = True) -> ServiceResponse[List[Any]]:
        """Filter alerts by state."""
        try:
            logger.info(f"Retrieving alerts for state {state} (active_only={active_only})")
            records = await self._repo.find_by_state(state, active_only=active_only)
            
            for r in records:
                r["_id"] = str(r["_id"])
                
            return ServiceResponse.ok("Alerts retrieved.", data=records)
        except Exception as e:
            logger.exception(f"Exception retrieving alerts for {state}.")
            return ServiceResponse.fail("Database error.")

    async def deactivate_alert(self, alert_id: str) -> ServiceResponse[Any]:
        """Mark an alert as inactive."""
        try:
            logger.info(f"Deactivating alert {alert_id}")
            update_data = {
                "active": False,
                "updated_at": datetime.now(tz=timezone.utc)
            }
            success = await self._repo.update_one(alert_id, update_data)
            
            if not success:
                return ServiceResponse.fail(f"Failed to deactivate alert {alert_id}. It may not exist.")
                
            return ServiceResponse.ok("Alert deactivated successfully.")
        except Exception as e:
            logger.exception(f"Exception deactivating alert {alert_id}.")
            return ServiceResponse.fail("Database error.")
