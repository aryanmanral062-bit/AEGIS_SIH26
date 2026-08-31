"""
AEGIS Backend - Relocation Service
"""
import logging
from typing import Any, List
from app.database.repositories.relocation_repository import RelocationRepository
from app.relocation.schemas import RelocationPlanRequest
from app.relocation.planner import RelocationPlanner
from app.services.evaluation_service import EvaluationService
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class RelocationService:
    def __init__(self, repository: RelocationRepository, evaluation_service: EvaluationService):
        self._repo = repository
        self._eval_svc = evaluation_service
        self._planner = RelocationPlanner()

    async def generate_relocation_plan(self, request: RelocationPlanRequest) -> ServiceResponse[Any]:
        logger.info(f"Generating Relocation Plan for {request.district}")
        
        # 1. Fetch Candidates & Routes from Module 8 Evaluation Service
        eval_resp = await self._eval_svc.evaluate_district_options(district=request.district, state=request.state)
        
        if not eval_resp.success:
            return ServiceResponse.error("Failed to retrieve shelter evaluations for planning.")
            
        candidates = [c["shelter"] for c in eval_resp.data.get("candidates", [])]
        routes = eval_resp.data.get("route_evaluations", [])
        
        # 2. Run the deterministic Planner Engine
        plan = self._planner.generate_plan(request, candidates, routes)
        
        # 3. Persist
        doc = plan.model_dump(exclude_none=True)
        inserted_id = await self._repo.insert_one(doc)
        doc['_id'] = str(doc['_id'])
        return ServiceResponse.ok("Relocation plan generated successfully.", data=doc)

    async def get_plan(self, plan_id: str) -> ServiceResponse[Any]:
        doc = await self._repo.find_by_id(plan_id)
        if doc: doc["_id"] = str(doc["_id"])
        return ServiceResponse.ok("Plan retrieved.", data=doc)

    async def get_district_plans(self, district: str) -> ServiceResponse[List[Any]]:
        docs = await self._repo.find_by_district(district)
        for d in docs: d["_id"] = str(d["_id"])
        return ServiceResponse.ok("District plans retrieved.", data=docs)

    async def get_allocation_status(self) -> ServiceResponse[List[Any]]:
        docs = await self._repo.get_allocation_status()
        for d in docs: d["_id"] = str(d["_id"])
        return ServiceResponse.ok("Allocation status retrieved.", data=docs)
