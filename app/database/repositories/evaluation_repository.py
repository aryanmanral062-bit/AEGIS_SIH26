"""
AEGIS Backend - Evaluation Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class EvaluationRepository(BaseRepository):
    COLLECTION_NAME = "evaluation_summaries"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_summary_by_district(self, district: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"district": district}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)
