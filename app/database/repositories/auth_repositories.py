"""
AEGIS Backend - User & Audit Repositories
"""
from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.repositories.base import BaseRepository

class UserRepository(BaseRepository):
    COLLECTION_NAME = "users"
    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])
        
    async def find_by_username(self, username: str) -> Dict[str, Any]:
        return await self.collection.find_one({"username": username})

class AuditRepository(BaseRepository):
    COLLECTION_NAME = "audit_logs"
    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database[self.COLLECTION_NAME])

    async def get_recent_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.collection.find().sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)
