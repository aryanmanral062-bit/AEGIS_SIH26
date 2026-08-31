"""
AEGIS Backend - Route Models
"""
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime, timezone
import uuid
from app.models.shelter import CandidateShelter

class RouteEvaluation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    source_district: str
    destination_shelter_id: str
    estimated_distance_km: float
    estimated_travel_time_mins: float
    road_availability: float # percentage 0-100
    route_status: str # Clear, Caution, Blocked
    flood_affected_roads: int
    landslide_affected_roads: int
    temporary_closure_status: bool
    is_mock_data: bool = True
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

class EvaluationSummary(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    district: str
    candidates: List[CandidateShelter]
    route_evaluations: List[RouteEvaluation]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
