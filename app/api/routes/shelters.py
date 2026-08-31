"""
AEGIS Backend - Shelter API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, status
from app.schemas.response import ServiceResponse
from app.models.shelter import Shelter
from app.services.shelter_service import ShelterService
from app.api.dependencies.evaluation import get_shelter_service

router = APIRouter(prefix="/shelters", tags=["Shelters"])

@router.post("", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def create_shelter(
    shelter: Shelter,
    service: ShelterService = Depends(get_shelter_service)
):
    """Add a new shelter to the database."""
    return await service.add_shelter(shelter)

@router.get("/district/{district}", response_model=ServiceResponse[List[Any]])
async def get_shelters_by_district(
    district: str,
    service: ShelterService = Depends(get_shelter_service)
):
    """Retrieve shelters in a specific district."""
    return await service.get_shelters_by_district(district)
