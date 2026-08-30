"""
AEGIS Backend - Rainfall Model
==============================

Pydantic models representing rainfall observations stored in MongoDB.

These models validate rainfall data received from connectors before
it is persisted to the database.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class RainfallModel(BaseModel):
    """
    Rainfall observation document.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    state: str = Field(
        ...,
        description="State name",
    )

    district: str = Field(
        ...,
        description="District name",
    )

    actual_rainfall_mm: float = Field(
        ...,
        description="Observed rainfall in millimetres",
    )

    normal_rainfall_mm: float = Field(
        ...,
        description="Normal rainfall in millimetres",
    )

    departure_percent: float = Field(
        ...,
        description="Departure from normal rainfall (%)",
    )

    period: str = Field(
        ...,
        description="Rainfall reporting period",
    )

    data_date: str = Field(
        ...,
        description="Date of rainfall record",
    )

    data_source: str = Field(
        ...,
        description="Source of rainfall data (mock/live)",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
    )


class RainfallCreate(BaseModel):
    """
    Request model for inserting rainfall data.
    """

    state: str
    district: str
    actual_rainfall_mm: float
    normal_rainfall_mm: float
    departure_percent: float
    period: str
    data_date: str
    data_source: str


class RainfallResponse(RainfallModel):
    """
    API response model.
    """

    id: Optional[str] = None