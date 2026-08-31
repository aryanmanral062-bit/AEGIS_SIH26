"""
AEGIS Backend - Weather Service
===============================
Handles business logic for weather observations.
"""
import logging
from typing import List, Optional, Any

from app.database.repositories.weather_repository import WeatherRepository
from app.models.weather import WeatherModel
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)


class WeatherService:
    """Service layer for handling weather data operations."""

    def __init__(self, repository: WeatherRepository):
        self._repo = repository

    async def save_observation(self, observation: WeatherModel) -> ServiceResponse[Any]:
        """Save a single weather observation."""
        try:
            logger.info(f"Saving weather observation for station: {observation.station_code}")
            
            # Convert to dict for MongoDB
            doc = observation.model_dump(exclude_none=True)
            result_id = await self._repo.insert_one(doc)
            
            if not result_id:
                return ServiceResponse.fail("Failed to save weather observation.")
            
            return ServiceResponse.ok("Observation saved successfully.", data={"id": str(result_id)})
        except Exception as e:
            logger.exception("Exception while saving weather observation.")
            return ServiceResponse.fail(f"Internal error: {str(e)}")

    async def get_latest_by_station(self, station_code: str, limit: int = 10) -> ServiceResponse[List[Any]]:
        """Retrieve latest observations for a specific station."""
        try:
            logger.info(f"Retrieving observations for station {station_code}")
            records = await self._repo.find_by_station(station_code, limit=limit)
            
            if not records:
                return ServiceResponse.fail(f"No records found for station {station_code}")
            
            # Serialize _id for JSON compliance
            for r in records:
                r["_id"] = str(r["_id"])
                
            return ServiceResponse.ok("Records retrieved.", data=records)
        except Exception as e:
            logger.exception(f"Exception retrieving weather for {station_code}")
            return ServiceResponse.fail("Database error while retrieving observations.")
