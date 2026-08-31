"""
AEGIS Backend - Shelter Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class ShelterRepository(BaseRepository):
    COLLECTION_NAME = "shelters"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_by_district(self, district: str, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"district": district}).limit(limit)
        return await cursor.to_list(length=limit)

    async def find_available_shelters(self, state: str, limit: int = 100) -> List[Dict[str, Any]]:
        cursor = self.collection.find({
            "state": state, 
            "status": "Open",
            "available_capacity": {"$gt": 0}
        }).limit(limit)
        return await cursor.to_list(length=limit)
