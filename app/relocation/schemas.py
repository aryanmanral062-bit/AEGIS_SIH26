"""
AEGIS Backend - Relocation Schemas (Output Models)
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone
import uuid

class PriorityGroup(BaseModel):
    group_name: str
    population: int
    priority_level: int

class PopulationAllocation(BaseModel):
    priority_group: str
    allocated_count: int

class ShelterAssignment(BaseModel):
    shelter_id: str
    shelter_name: str
    assigned_population: int
    expected_travel_route: str
    estimated_travel_time_mins: float
    allocations: List[PopulationAllocation]

class RelocationPlan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    district: str
    state: str
    total_population_to_evacuate: int
    successfully_allocated: int
    unallocated_overflow: int
    assigned_shelters: List[ShelterAssignment]
    confidence_score: float
    reasons: List[str]
    recommendations: List[str]
    capacity_warnings: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

class RelocationPlanRequest(BaseModel):
    district: str
    state: str
    total_population: int
    priority_groups: List[PriorityGroup] = []
