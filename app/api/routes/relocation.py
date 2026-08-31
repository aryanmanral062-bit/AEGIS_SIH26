"""
AEGIS Backend - Relocation API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, status
from app.schemas.response import ServiceResponse
from app.relocation.schemas import RelocationPlanRequest
from app.services.relocation_service import RelocationService
from app.api.dependencies.relocation import get_relocation_service

router = APIRouter(prefix="/relocation", tags=["Relocation & Allocation"])

@router.post("/plan", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def create_relocation_plan(
    req: RelocationPlanRequest,
    service: RelocationService = Depends(get_relocation_service)
):
    """Automatically generates an evacuation and shelter allocation plan."""
    return await service.generate_relocation_plan(req)

@router.get("/district/{district}", response_model=ServiceResponse[List[Any]])
async def get_district_plans(
    district: str,
    service: RelocationService = Depends(get_relocation_service)
):
    """Retrieve historical relocation plans for a specific district."""
    return await service.get_district_plans(district)

@router.get("/allocation/status", response_model=ServiceResponse[List[Any]])
async def get_allocation_status(
    service: RelocationService = Depends(get_relocation_service)
):
    """Retrieve global allocation status across recent plans."""
    return await service.get_allocation_status()

@router.get("/{plan_id}", response_model=ServiceResponse[Any])
async def get_plan_by_id(
    plan_id: str,
    service: RelocationService = Depends(get_relocation_service)
):
    """Fetch a specific relocation plan by its ID."""
    return await service.get_plan(plan_id)
