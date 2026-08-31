"""
AEGIS Backend - Relocation Dependencies
"""
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.mongodb import get_database
from app.database.repositories.relocation_repository import RelocationRepository
from app.services.relocation_service import RelocationService
from app.services.evaluation_service import EvaluationService
from app.api.dependencies.evaluation import get_evaluation_service

def get_relocation_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> RelocationRepository:
    return RelocationRepository(db)

def get_relocation_service(
    repo: RelocationRepository = Depends(get_relocation_repository),
    eval_svc: EvaluationService = Depends(get_evaluation_service)
) -> RelocationService:
    return RelocationService(repo, eval_svc)
