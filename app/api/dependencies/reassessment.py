"""
AEGIS Backend - Reassessment Dependencies
"""
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.mongodb import get_database
from app.database.repositories.reassessment_repository import PlanVersionRepository
from app.reassessment.reassessment_engine import ReassessmentEngine
from app.database.repositories.relocation_repository import RelocationRepository
from app.api.dependencies.relocation import get_relocation_repository

def get_plan_version_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> PlanVersionRepository:
    return PlanVersionRepository(db)

def get_reassessment_engine(repo: PlanVersionRepository = Depends(get_plan_version_repository)) -> ReassessmentEngine:
    return ReassessmentEngine(repo)
