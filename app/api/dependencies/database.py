from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.mongodb import get_database

def get_database_dependency(db: AsyncIOMotorDatabase = Depends(get_database)) -> AsyncIOMotorDatabase:
    return db
