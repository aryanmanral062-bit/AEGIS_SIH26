"""
AEGIS Backend - Evaluation Service
Combines Shelter and Route assessments.
"""
import logging
from typing import Any, List
from app.database.repositories.evaluation_repository import EvaluationRepository
from app.services.shelter_service import ShelterService
from app.services.route_service import RouteService
from app.models.route import EvaluationSummary
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class EvaluationService:
    def __init__(self, repository: EvaluationRepository, shelter_service: ShelterService, route_service: RouteService):
        self._repo = repository
        self._shelter_service = shelter_service
        self._route_service = route_service

    async def evaluate_district_options(self, district: str, state: str) -> ServiceResponse[Any]:
        logger.info(f"Evaluating shelter & route options for {district}, {state}")
        
        # 1. Candidate Shelter Selection
        candidates = await self._shelter_service.get_candidate_shelters(state=state, top_n=5)
        
        # 2. Route Assessment
        routes = self._route_service.evaluate_routes(source_district=district, candidates=candidates)
        
        # 3. Create Summary
        summary = EvaluationSummary(
            district=district,
            candidates=candidates,
            route_evaluations=routes
        )
        
        # 4. Persist
        doc = summary.model_dump(exclude_none=True)
        await self._repo.insert_one(doc)
        doc['_id'] = str(doc['_id'])
        return ServiceResponse.ok("Evaluation complete.", data=doc)
        
    async def get_summary_history(self, district: str) -> ServiceResponse[List[Any]]:
        docs = await self._repo.find_summary_by_district(district)
        for d in docs: d["_id"] = str(d["_id"])
        return ServiceResponse.ok("Summaries retrieved.", data=docs)
