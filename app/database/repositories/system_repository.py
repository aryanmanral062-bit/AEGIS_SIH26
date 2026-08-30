"""
AEGIS Backend - System Repository
=================================

Repository responsible for storing and retrieving system-level
information such as connector health, deployment status,
application heartbeat, and future monitoring metrics.

This repository contains only database logic.
Business logic belongs in the service layer.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class SystemRepository(BaseRepository):
    """
    Repository for backend system information.
    """

    COLLECTION_NAME = "system_status"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def get_latest_status(self) -> Optional[Dict[str, Any]]:
        """
        Return the latest recorded system status.
        """

        return await self.collection.find_one(
            {},
            sort=[("timestamp", -1)],
        )

    async def get_connector_status(
        self,
        connector_name: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Return latest status of a specific connector.
        """

        return await self.collection.find_one(
            {"connector": connector_name},
            sort=[("timestamp", -1)],
        )

    async def list_connector_status(
        self,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Return latest connector status records.
        """

        cursor = (
            self.collection.find({})
            .sort("timestamp", -1)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def update_connector_status(
        self,
        connector_name: str,
        status: str,
        details: Dict[str, Any],
    ) -> int:
        """
        Update connector status.
        """

        return await self.update_one(
            {"connector": connector_name},
            {
                "status": status,
                **details,
            },
        )

    async def create_indexes(self) -> None:
        """
        Create indexes used by system queries.
        Safe to execute multiple times.
        """

        await self.collection.create_index("connector")
        await self.collection.create_index("status")
        await self.collection.create_index("timestamp")

        logger.info(
            "SystemRepository indexes created successfully."
        )