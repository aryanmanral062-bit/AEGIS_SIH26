"""
AEGIS Backend - Rainfall Repository
===================================

Repository for rainfall-related database operations.

This repository contains only database access logic.
Business logic belongs in the service layer.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class RainfallRepository(BaseRepository):
    """
    Repository responsible for rainfall data.
    """

    COLLECTION_NAME = "rainfall"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_by_state(
        self,
        state: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Return rainfall records for a state.
        """

        cursor = (
            self.collection.find(
                {"state": state}
            )
            .sort("data_date", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def find_by_district(
        self,
        district: str,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Return rainfall records for a district.
        """

        cursor = (
            self.collection.find(
                {"district": district}
            )
            .sort("data_date", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def latest_records(
        self,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Return latest rainfall records.
        """

        cursor = (
            self.collection.find({})
            .sort("data_date", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def find_above_threshold(
        self,
        rainfall_mm: float,
    ) -> List[Dict[str, Any]]:
        """
        Return districts with rainfall greater than or equal to
        the specified threshold.
        """

        cursor = self.collection.find(
            {
                "actual_rainfall_mm": {
                    "$gte": rainfall_mm
                }
            }
        ).sort("actual_rainfall_mm", -1)

        return await cursor.to_list(length=None)

    async def find_positive_departure(
        self,
        departure_percent: float,
    ) -> List[Dict[str, Any]]:
        """
        Return districts having rainfall departure greater than or
        equal to the supplied percentage.
        """

        cursor = self.collection.find(
            {
                "departure_percent": {
                    "$gte": departure_percent
                }
            }
        ).sort("departure_percent", -1)

        return await cursor.to_list(length=None)

    async def latest_state_record(
        self,
        state: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Return the latest rainfall record for a state.
        """

        return await self.collection.find_one(
            {"state": state},
            sort=[("data_date", -1)],
        )

    async def create_indexes(self) -> None:
        """
        Create indexes used by rainfall queries.

        Safe to execute multiple times.
        """

        await self.collection.create_index("state")
        await self.collection.create_index("district")
        await self.collection.create_index("data_date")
        await self.collection.create_index("actual_rainfall_mm")
        await self.collection.create_index("departure_percent")

        logger.info(
            "RainfallRepository indexes created successfully."
        )