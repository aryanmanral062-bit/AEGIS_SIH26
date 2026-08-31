"""
AEGIS Backend - Risk API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, status
from app.schemas.response import ServiceResponse
from app.models.risk import RiskCalculateRequest
from app.services.risk_service import RiskService
from app.api.dependencies.risk import get_risk_service

router = APIRouter(prefix="/risk", tags=["Risk Assessment"])

@router.post("/calculate", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def calculate_risk(
    req: RiskCalculateRequest,
    service: RiskService = Depends(get_risk_service)
):
    """Calculate and store a new disaster risk assessment for a district."""
    return await service.calculate_and_store_risk(req)

@router.get("/high", response_model=ServiceResponse[List[Any]])
async def get_high_risk_districts(
    service: RiskService = Depends(get_risk_service)
):
    """Retrieve all districts currently categorized as High or Critical risk."""
    return await service.get_high_risk()

@router.get("/{district}", response_model=ServiceResponse[List[Any]])
async def get_district_risk(
    district: str,
    service: RiskService = Depends(get_risk_service)
):
    """Retrieve the risk assessment history for a specific district."""
    return await service.get_district_risk(district)

@router.get("/state/{state}", response_model=ServiceResponse[List[Any]])
async def get_state_risk(
    state: str,
    service: RiskService = Depends(get_risk_service)
):
    """Retrieve all recent risk assessments for a specific state."""
    return await service.get_state_risk(state)
