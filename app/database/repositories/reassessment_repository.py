"""
AEGIS Backend - Reassessment Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class PlanVersionRepository(BaseRepository):
    COLLECTION_NAME = "plan_versions"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_versions_by_plan(self, original_plan_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"original_plan_id": original_plan_id}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)
