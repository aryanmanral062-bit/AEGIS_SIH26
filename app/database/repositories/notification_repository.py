"""
AEGIS Backend - Notification Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class NotificationRepository(BaseRepository):
    COLLECTION_NAME = "notifications"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find().sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)
