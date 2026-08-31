"""
AEGIS Backend - Reassessment Engine (Service Facade)
"""
import logging
from typing import Dict, Any, List
from app.reassessment.change_detector import ChangeDetectionService
from app.reassessment.plan_validator import ValidationService
from app.reassessment.impact_analyzer import ImpactAnalysisService
from app.reassessment.reallocator import ReallocationService
from app.reassessment.schemas import ReassessmentResult
from app.database.repositories.reassessment_repository import PlanVersionRepository
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class ReassessmentEngine:
    def __init__(self, version_repo: PlanVersionRepository):
        self._repo = version_repo
        self.detector = ChangeDetectionService()
        self.validator = ValidationService()
        self.analyzer = ImpactAnalysisService()
        self.reallocator = ReallocationService()

    async def run_reassessment(self, plan: Dict[str, Any], incoming_events: List[Dict[str, Any]]) -> ServiceResponse[Any]:
        logger.info(f"Running dynamic reassessment for plan {plan.get('_id')}")
        
        changes = self.detector.detect_changes(current_state={}, new_events=incoming_events)
        is_valid = self.validator.validate_plan(plan, changes)
        impact = self.analyzer.analyze_impact(plan, changes)
        
        if not is_valid:
            logger.warning(f"Plan {plan.get('_id')} invalidated. {impact.displaced_population} displaced.")
            new_version = self.reallocator.generate_new_version(plan, impact.displaced_population, changes)
            
            doc = new_version.model_dump(exclude_none=True)
            await self._repo.insert_one(doc)
            doc["_id"] = str(doc["_id"])
            
            return ServiceResponse.ok("Reallocation triggered and new version created.", data=doc)
            
        return ServiceResponse.ok("Plan remains valid. No reallocation needed.", data={})
