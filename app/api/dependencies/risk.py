"""
AEGIS Backend - Risk Dependencies
"""
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.mongodb import get_database
from app.database.repositories.risk_repository import RiskRepository
from app.services.risk_service import RiskService

def get_risk_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> RiskRepository:
    return RiskRepository(db)

def get_risk_service(repo: RiskRepository = Depends(get_risk_repository)) -> RiskService:
    return RiskService(repo)
