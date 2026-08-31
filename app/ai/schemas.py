"""
AEGIS Backend - AI Engine Schemas
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime, timezone

class RiskAssessmentInput(BaseModel):
    """Data sent from Services to the AI Engine for evaluation."""
    weather_data: Optional[dict] = Field(default=None, description="Latest weather observations")
    rainfall_data: Optional[dict] = Field(default=None, description="Latest rainfall records")
    active_alerts: List[dict] = Field(default_factory=list, description="Currently active government alerts")

class RiskAssessmentOutput(BaseModel):
    """Final decision output from the AI Engine."""
    success: bool
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: str
    decision: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    reasons: List[str]
    recommendations: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    error_message: Optional[str] = None
