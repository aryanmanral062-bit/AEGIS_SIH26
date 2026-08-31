"""
AEGIS Backend - Reassessment Schemas
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid

class PlanChange(BaseModel):
    trigger_event: str
    description: str
    severity: str # Low, Medium, High, Critical
    affected_shelter_id: Optional[str] = None
    affected_route_id: Optional[str] = None

class ImpactSummary(BaseModel):
    impacted_plan_ids: List[str]
    displaced_population: int
    critical_changes: List[PlanChange]

class PlanVersion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    original_plan_id: str
    version_number: str
    previous_version_id: Optional[str]
    change_reason: str
    generated_by: str = "SYSTEM_REASSESSMENT"
    safe_assignments: List[Dict[str, Any]]
    new_assignments: List[Dict[str, Any]]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

class ReassessmentResult(BaseModel):
    plan_id: str
    is_valid: bool
    impact_summary: ImpactSummary

class ReallocationResult(BaseModel):
    original_plan_id: str
    new_version_id: str
    version_number: str
    displaced_count: int
    reassigned_count: int
