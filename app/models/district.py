"""
AEGIS Backend - District Model
==============================

Pydantic models representing district-level information used by AEGIS.

This model acts as a common reference for weather, rainfall,
alerts and future AI risk assessment modules.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DistrictModel(BaseModel):
    """
    District information stored in MongoDB.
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

    district_code: Optional[str] = Field(
        default=None,
        description="Government district code if available",
    )

    latitude: float = Field(
        ...,
        description="District centroid latitude",
    )

    longitude: float = Field(
        ...,
        description="District centroid longitude",
    )

    population: Optional[int] = Field(
        default=None,
        description="Population (prototype/demo value)",
    )

    area_sq_km: Optional[float] = Field(
        default=None,
        description="District area in square kilometres",
    )

    risk_level: Optional[str] = Field(
        default="Unknown",
        description="Current AI risk level",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
    )


class DistrictCreate(BaseModel):
    """
    Request model.
    """

    state: str
    district: str
    district_code: Optional[str] = None
    latitude: float
    longitude: float
    population: Optional[int] = None
    area_sq_km: Optional[float] = None
    risk_level: Optional[str] = "Unknown"


class DistrictResponse(DistrictModel):
    """
    API response model.
    """

    id: Optional[str] = None