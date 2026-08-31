"""
AEGIS Backend - Relocation Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class RelocationRepository(BaseRepository):
    COLLECTION_NAME = "relocation_plans"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_by_district(self, district: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"district": district}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_allocation_status(self) -> List[Dict[str, Any]]:
        # Retrieves the latest plans to show overall status (simplified)
        cursor = self.collection.find().sort("timestamp", -1).limit(50)
        return await cursor.to_list(length=50)
