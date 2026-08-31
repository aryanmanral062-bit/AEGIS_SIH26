from fastapi import Depends
from app.database.repositories.system_repository import SystemRepository
from app.api.dependencies.repositories import get_system_repository
from app.services.system_service import SystemService

def get_system_service(
    repo: SystemRepository = Depends(get_system_repository)
) -> SystemService:
    return SystemService(repo)
