"""
AEGIS Backend - Reallocation Service
"""
from typing import Dict, Any, List
from app.reassessment.schemas import PlanVersion, ReallocationResult
from app.reassessment.utils import generate_version_string

class ReallocationService:
    def generate_new_version(self, old_plan: Dict[str, Any], displaced_count: int, changes: List[Any]) -> PlanVersion:
        """Generates a new plan version, reusing safe assignments and tracking reallocations."""
        
        safe_assignments = []
        new_assignments = [] # Mock new assignments for displaced
        
        # MOCK Reallocation logic for prototype
        if displaced_count > 0:
            new_assignments.append({
                "shelter_id": "backup_shelter_001",
                "shelter_name": "State Emergency Backup Shelter",
                "assigned_population": displaced_count,
                "note": "Reallocated dynamically due to change event"
            })
            
        return PlanVersion(
            original_plan_id=old_plan.get("_id", "unknown"),
            version_number=generate_version_string("v1.0"),
            previous_version_id=old_plan.get("latest_version_id", None),
            change_reason="Dynamic Reallocation Triggered",
            safe_assignments=old_plan.get("assigned_shelters", []),
            new_assignments=new_assignments
        )
