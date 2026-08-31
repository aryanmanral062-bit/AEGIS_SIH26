from fastapi import Depends
from app.database.repositories.rainfall_repository import RainfallRepository
from app.api.dependencies.repositories import get_rainfall_repository
from app.services.rainfall_service import RainfallService

def get_rainfall_service(
    repo: RainfallRepository = Depends(get_rainfall_repository)
) -> RainfallService:
    return RainfallService(repo)
