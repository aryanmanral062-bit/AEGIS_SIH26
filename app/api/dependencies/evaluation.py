"""
AEGIS Backend - Evaluation Dependencies
"""
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.database.mongodb import get_database
from app.database.repositories.shelter_repository import ShelterRepository
from app.database.repositories.evaluation_repository import EvaluationRepository
from app.services.shelter_service import ShelterService
from app.services.route_service import RouteService
from app.services.evaluation_service import EvaluationService

def get_shelter_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> ShelterRepository:
    return ShelterRepository(db)

def get_evaluation_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> EvaluationRepository:
    return EvaluationRepository(db)

def get_shelter_service(repo: ShelterRepository = Depends(get_shelter_repository)) -> ShelterService:
    return ShelterService(repo)

def get_route_service() -> RouteService:
    return RouteService()

def get_evaluation_service(
    repo: EvaluationRepository = Depends(get_evaluation_repository),
    shelter_svc: ShelterService = Depends(get_shelter_service),
    route_svc: RouteService = Depends(get_route_service)
) -> EvaluationService:
    return EvaluationService(repo, shelter_svc, route_svc)
