"""
AEGIS Backend - Impact Analysis Service
"""
from typing import List, Dict, Any
from app.reassessment.schemas import ImpactSummary, PlanChange

class ImpactAnalysisService:
    def analyze_impact(self, plan: Dict[str, Any], changes: List[PlanChange]) -> ImpactSummary:
        """Determines which populations are affected by the changes."""
        displaced = 0
        critical_shelters = {c.affected_shelter_id for c in changes if c.trigger_event == "SHELTER_CLOSED"}
        
        for assignment in plan.get("assigned_shelters", []):
            if assignment.get("shelter_id") in critical_shelters:
                displaced += assignment.get("assigned_population", 0)
                
        return ImpactSummary(
            impacted_plan_ids=[plan.get("_id", "unknown_plan")],
            displaced_population=displaced,
            critical_changes=changes
        )
