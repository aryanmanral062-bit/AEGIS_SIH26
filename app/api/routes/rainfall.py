"""
AEGIS Backend - Rainfall API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.response import ServiceResponse
from app.services.rainfall_service import RainfallService
from app.models.rainfall import RainfallModel
from app.api.dependencies.rainfall import get_rainfall_service

router = APIRouter(prefix="/rainfall", tags=["Rainfall"])

@router.get("", response_model=ServiceResponse[List[Any]])
async def get_all_rainfall(
    service: RainfallService = Depends(get_rainfall_service)
):
    """Retrieve heavy rainfall districts."""
    response = await service.get_heavy_rainfall_districts()
    return response

@router.get("/state/{state}", response_model=ServiceResponse[List[Any]])
async def get_rainfall_by_state(
    state: str,
    limit: int = 50,
    service: RainfallService = Depends(get_rainfall_service)
):
    """Retrieve rainfall history for a specific state."""
    response = await service.get_by_state(state, limit)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=response.message)
    return response

@router.get("/district/{district}", response_model=ServiceResponse[List[Any]])
async def get_rainfall_by_district(
    district: str,
    service: RainfallService = Depends(get_rainfall_service)
):
    """Retrieve rainfall history for a specific district."""
    return ServiceResponse.ok(f"Rainfall for district {district}", data=[])

@router.post("", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def create_rainfall_record(
    record: RainfallModel,
    service: RainfallService = Depends(get_rainfall_service)
):
    """Store a new rainfall record in the database."""
    response = await service.store_record(record)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=response.message)
    return response
