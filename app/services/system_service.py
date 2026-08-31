"""
AEGIS Backend - System Service
==============================
Handles business logic for system health and monitoring.
"""
import logging
from typing import List, Optional, Any
from datetime import datetime, timezone

from app.database.repositories.system_repository import SystemRepository
from app.models.system import SystemStatusModel
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)


class SystemService:
    """Service layer for system tracking."""

    def __init__(self, repository: SystemRepository):
        self._repo = repository

    async def record_health_status(self, health: SystemStatusModel) -> ServiceResponse[Any]:
        """Store a backend heartbeat / health check."""
        try:
            logger.info("Recording system health status.")
            
            doc = health.model_dump(exclude_none=True)
            result_id = await self._repo.insert_one(doc)
            
            if not result_id:
                return ServiceResponse.fail("Failed to store health status.")
                
            return ServiceResponse.ok("Health status recorded.", data={"id": str(result_id)})
        except Exception as e:
            logger.exception("Exception while recording health status.")
            return ServiceResponse.fail(f"Internal error: {str(e)}")

    async def get_latest_health(self) -> ServiceResponse[Any]:
        """Retrieve the most recent heartbeat status."""
        try:
            logger.info("Retrieving latest health status.")
            records = await self._repo.get_latest_health()
            
            if not records:
                return ServiceResponse.fail("No health records found.")
                
            latest = records[0]
            latest["_id"] = str(latest["_id"])
            
            return ServiceResponse.ok("Latest health status retrieved.", data=latest)
        except Exception as e:
            logger.exception("Exception retrieving health status.")
            return ServiceResponse.fail("Database error.")
