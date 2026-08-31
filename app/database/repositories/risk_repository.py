"""
AEGIS Backend - Risk Repository
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class RiskRepository(BaseRepository):
    COLLECTION_NAME = "risk_assessments"

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def find_by_district(self, district: str, limit: int = 10) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"district": district}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def find_by_state(self, state: str, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find({"state": state}).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def find_high_risk(self, limit: int = 50) -> List[Dict[str, Any]]:
        # High (51-75) and Critical (76-100) are > 50
        cursor = self.collection.find({"overall_risk_score": {"$gt": 50}}).sort("overall_risk_score", -1).limit(limit)
        return await cursor.to_list(length=limit)
