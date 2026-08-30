"""
AEGIS Backend - Weather Repository
==================================

Repository for weather-related database operations.

This repository contains only database access logic.
Business logic belongs in the service layer.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class WeatherRepository(BaseRepository):
    """
    Repository for weather data.
    """

    COLLECTION_NAME = "weather"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_by_station(
        self,
        station_code: str,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Return weather records for a station.
        """

        cursor = (
            self.collection.find(
                {"station_code": station_code}
            )
            .sort("observation_time", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def find_latest_station_record(
        self,
        station_code: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Return the latest observation for a station.
        """

        return await self.collection.find_one(
            {"station_code": station_code},
            sort=[("observation_time", -1)],
        )

    async def find_by_state(
        self,
        state: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Return weather records filtered by state.
        """

        cursor = (
            self.collection.find(
                {"state": state}
            )
            .sort("observation_time", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def find_by_district(
        self,
        district: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Return weather records filtered by district.
        """

        cursor = (
            self.collection.find(
                {"district": district}
            )
            .sort("observation_time", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def latest_records(
        self,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Return latest weather observations.
        """

        cursor = (
            self.collection.find({})
            .sort("observation_time", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def create_indexes(self) -> None:
        """
        Create MongoDB indexes for efficient queries.
        Safe to execute multiple times.
        """

        await self.collection.create_index("station_code")
        await self.collection.create_index("state")
        await self.collection.create_index("district")
        await self.collection.create_index("observation_time")

        logger.info(
            "WeatherRepository indexes created successfully."
        )