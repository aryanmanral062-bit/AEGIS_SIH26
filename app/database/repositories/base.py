"""
AEGIS Backend - Base Repository
===============================

Provides a generic asynchronous repository that all MongoDB repositories
inherit from.

Responsibilities:
- CRUD operations
- Pagination
- Filtering
- Sorting
- Consistent logging
- Error handling

This module contains NO business logic.
Business logic belongs in the service layer.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo import ASCENDING

logger = logging.getLogger(__name__)


class BaseRepository:
    """
    Base MongoDB repository.

    Every repository inherits from this class.
    """

    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def insert_one(self, document: Dict[str, Any]) -> str:
        """Insert a single document."""

        result = await self.collection.insert_one(document)

        logger.info(
            "Inserted document into '%s' (%s)",
            self.collection.name,
            result.inserted_id,
        )

        return str(result.inserted_id)

    async def find_by_id(
        self,
        document_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Find document by ObjectId."""

        if not ObjectId.is_valid(document_id):
            return None

        return await self.collection.find_one(
            {"_id": ObjectId(document_id)}
        )

    async def find_one(
        self,
        filters: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """Find one document."""

        return await self.collection.find_one(filters)

    async def find_many(
        self,
        filters: Optional[Dict[str, Any]] = None,
        skip: int = 0,
        limit: int = 100,
        sort_field: str = "_id",
        ascending: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Find multiple documents.
        """

        filters = filters or {}

        cursor = (
            self.collection.find(filters)
            .sort(
                sort_field,
                ASCENDING if ascending else -1,
            )
            .skip(skip)
            .limit(limit)
        )

        return await cursor.to_list(length=limit)

    async def update_one(
        self,
        filters: Dict[str, Any],
        update: Dict[str, Any],
    ) -> int:
        """
        Update a single document.
        """

        result = await self.collection.update_one(
            filters,
            {"$set": update},
        )

        logger.info(
            "Updated %s document(s) in '%s'",
            result.modified_count,
            self.collection.name,
        )

        return result.modified_count

    async def delete_one(
        self,
        filters: Dict[str, Any],
    ) -> int:
        """
        Delete a single document.
        """

        result = await self.collection.delete_one(filters)

        logger.info(
            "Deleted %s document(s) from '%s'",
            result.deleted_count,
            self.collection.name,
        )

        return result.deleted_count

    async def count(
        self,
        filters: Optional[Dict[str, Any]] = None,
    ) -> int:
        """
        Count matching documents.
        """

        filters = filters or {}

        return await self.collection.count_documents(filters)

    async def exists(
        self,
        filters: Dict[str, Any],
    ) -> bool:
        """
        Check whether a document exists.
        """

        count = await self.collection.count_documents(
            filters,
            limit=1,
        )

        return count > 0

    async def create_index(
        self,
        field: str,
        unique: bool = False,
    ) -> None:
        """
        Create an index.
        """

        await self.collection.create_index(
            field,
            unique=unique,
        )

        logger.info(
            "Index created on '%s.%s'",
            self.collection.name,
            field,
        )