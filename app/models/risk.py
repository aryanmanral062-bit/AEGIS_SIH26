"""
AEGIS Backend - Risk Assessment Model
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timezone
import uuid

class RiskAssessmentModel(BaseModel):
    """Schema for the final calculated risk assessment stored in MongoDB."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    district: str
    state: str
    hazard_score: float = Field(..., ge=0.0, le=100.0)
    exposure_score: float = Field(..., ge=0.0, le=100.0)
    vulnerability_score: float = Field(..., ge=0.0, le=100.0)
    overall_risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: str
    triggering_factors: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    data_source: str = "AEGIS_RISK_ENGINE"

class RiskCalculateRequest(BaseModel):
    """Input payload to trigger a new risk calculation."""
    district: str
    state: str
    rainfall_mm: float = 0.0
    active_alerts: List[str] = Field(default_factory=list, description="e.g. ['RED_FLOOD', 'ORANGE_CYCLONE']")
    population_density: Optional[float] = None
    elderly_percentage: Optional[float] = None
