"""
AEGIS Backend - Reassessment API Routes
"""
from typing import List, Any, Dict
from fastapi import APIRouter, Depends, status, HTTPException
from app.schemas.response import ServiceResponse
from app.api.dependencies.reassessment import get_reassessment_engine, get_plan_version_repository
from app.api.dependencies.relocation import get_relocation_repository
from app.database.repositories.relocation_repository import RelocationRepository
from app.database.repositories.reassessment_repository import PlanVersionRepository
from app.reassessment.reassessment_engine import ReassessmentEngine

router = APIRouter(prefix="/reassessment", tags=["Dynamic Reassessment"])

@router.post("/run/{plan_id}", response_model=ServiceResponse[Any])
async def run_reassessment(
    plan_id: str,
    events: List[Dict[str, Any]],
    engine: ReassessmentEngine = Depends(get_reassessment_engine),
    plan_repo: RelocationRepository = Depends(get_relocation_repository)
):
    """Triggers a dynamic reassessment for an existing plan based on new events."""
    plan = await plan_repo.find_by_id(plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Original relocation plan not found.")
    
    return await engine.run_reassessment(plan, events)

@router.get("/plans/{plan_id}/versions", response_model=ServiceResponse[List[Any]])
async def get_plan_versions(
    plan_id: str,
    repo: PlanVersionRepository = Depends(get_plan_version_repository)
):
    """Retrieves all version history (reallocations) for a specific plan."""
    docs = await repo.find_versions_by_plan(plan_id)
    for d in docs: d["_id"] = str(d["_id"])
    return ServiceResponse.ok("Plan versions retrieved.", data=docs)
