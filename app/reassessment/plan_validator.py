"""
AEGIS Backend - Plan Validation Service
"""
from typing import List, Dict, Any
from app.reassessment.schemas import PlanChange

class ValidationService:
    def validate_plan(self, plan: Dict[str, Any], changes: List[PlanChange]) -> bool:
        """Validates if an existing relocation plan is still safe."""
        if not changes:
            return True
            
        critical_shelters = {c.affected_shelter_id for c in changes if c.trigger_event == "SHELTER_CLOSED"}
        
        # Check if any assigned shelter is in the critical closures
        for assignment in plan.get("assigned_shelters", []):
            if assignment.get("shelter_id") in critical_shelters:
                return False
                
        # More validation rules would go here (e.g. routes)
        return True
