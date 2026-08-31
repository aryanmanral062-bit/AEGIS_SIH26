"""
AEGIS Backend - Evaluation API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, status
from app.schemas.response import ServiceResponse
from app.services.evaluation_service import EvaluationService
from app.api.dependencies.evaluation import get_evaluation_service

router = APIRouter(prefix="/evaluate", tags=["Evaluation & Routes"])

@router.post("/district/{district}", response_model=ServiceResponse[Any])
async def evaluate_district_options(
    district: str,
    state: str,
    service: EvaluationService = Depends(get_evaluation_service)
):
    """Evaluates candidate shelters and mock routes for an affected district."""
    return await service.evaluate_district_options(district, state)

@router.get("/summary/{district}", response_model=ServiceResponse[List[Any]])
async def get_evaluation_summaries(
    district: str,
    service: EvaluationService = Depends(get_evaluation_service)
):
    """Retrieve historical evaluation summaries for a district."""
    return await service.get_summary_history(district)
