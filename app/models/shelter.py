"""
AEGIS Backend - Shelter Models
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone
import uuid

class Shelter(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    name: str
    district: str
    state: str
    latitude: float
    longitude: float
    capacity: int
    current_occupancy: int = 0
    available_capacity: int
    shelter_type: str
    medical_availability: bool = False
    food_availability: bool = False
    water_availability: bool = False
    electricity_availability: bool = False
    accessibility_support: bool = False
    status: str = "Open" # Open, Full, Closed
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

class ShelterEvaluation(BaseModel):
    shelter_id: str
    suitability_score: float
    capacity_score: float
    facilities_score: float
    status_penalty: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

class CandidateShelter(BaseModel):
    shelter: Shelter
    evaluation: ShelterEvaluation
    rank: int
