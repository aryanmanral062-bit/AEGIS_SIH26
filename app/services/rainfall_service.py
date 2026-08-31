"""
AEGIS Backend - Rainfall Service
================================
Handles business logic for rainfall records and flood risk calculation.
"""
import logging
from typing import List, Optional, Any

from app.database.repositories.rainfall_repository import RainfallRepository
from app.models.rainfall import RainfallModel
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)


class RainfallService:
    """Service layer for handling rainfall data."""

    def __init__(self, repository: RainfallRepository):
        self._repo = repository

    async def store_record(self, record: RainfallModel) -> ServiceResponse[Any]:
        """Store a new rainfall record."""
        try:
            logger.info(f"Storing rainfall for {record.district}, {record.state}")
            
            doc = record.model_dump(exclude_none=True)
            result_id = await self._repo.insert_one(doc)
            
            if not result_id:
                return ServiceResponse.fail("Failed to store rainfall record.")
                
            return ServiceResponse.ok("Rainfall record stored.", data={"id": str(result_id)})
        except Exception as e:
            logger.exception("Exception while storing rainfall record.")
            return ServiceResponse.fail(f"Internal error: {str(e)}")

    async def get_by_state(self, state: str, limit: int = 50) -> ServiceResponse[List[Any]]:
        """Retrieve rainfall history for a specific state."""
        try:
            logger.info(f"Retrieving rainfall records for state {state}")
            records = await self._repo.find_by_state(state, limit=limit)
            
            if not records:
                return ServiceResponse.fail(f"No records found for {state}")
                
            for r in records:
                r["_id"] = str(r["_id"])
                
            return ServiceResponse.ok(f"Retrieved {len(records)} records.", data=records)
        except Exception as e:
            logger.exception(f"Exception retrieving rainfall for {state}")
            return ServiceResponse.fail("Database error.")

    async def get_heavy_rainfall_districts(self, threshold_mm: float = 64.5) -> ServiceResponse[List[Any]]:
        """
        Find districts with rainfall above a heavy threshold.
        (IMD defines heavy rainfall as > 64.5mm in 24h)
        """
        try:
            logger.info(f"Searching for heavy rainfall districts (> {threshold_mm}mm)")
            records = await self._repo.find_heavy_rainfall(threshold_mm=threshold_mm)
            
            for r in records:
                r["_id"] = str(r["_id"])
                
            msg = "Heavy rainfall districts found." if records else "No heavy rainfall districts currently."
            return ServiceResponse.ok(msg, data=records)
        except Exception as e:
            logger.exception("Exception retrieving heavy rainfall districts.")
            return ServiceResponse.fail("Database error.")
