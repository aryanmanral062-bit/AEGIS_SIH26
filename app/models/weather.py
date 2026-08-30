"""
AEGIS Backend - Weather Model
=============================

Pydantic model representing weather observations stored in MongoDB.

These models validate weather data received from connectors before
it is persisted to the database.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WeatherModel(BaseModel):
    """
    Weather observation document.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    station_code: str = Field(
        ...,
        description="IMD Station Code",
    )

    station_name: str = Field(
        ...,
        description="Weather station name",
    )

    state: str

    district: str

    latitude: float

    longitude: float

    temperature_c: float

    humidity_percent: float

    wind_speed_kmh: float

    wind_direction_deg: float

    pressure_hpa: float

    rainfall_mm: float

    visibility_km: float

    weather_condition: str

    observation_time: datetime

    data_source: str

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
    )


class WeatherCreate(BaseModel):
    """
    Request model for inserting weather data.
    """

    station_code: str
    station_name: str
    state: str
    district: str
    latitude: float
    longitude: float
    temperature_c: float
    humidity_percent: float
    wind_speed_kmh: float
    wind_direction_deg: float
    pressure_hpa: float
    rainfall_mm: float
    visibility_km: float
    weather_condition: str
    observation_time: datetime
    data_source: str


class WeatherResponse(WeatherModel):
    """
    API response model.
    """

    id: Optional[str] = None