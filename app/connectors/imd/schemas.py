"""
AEGIS Backend - IMD API Schemas
=================================
Pydantic schemas used at the FastAPI API layer (request parameters
and HTTP response bodies).

These are deliberately separate from the domain models in models.py:
  - models.py  : internal domain objects (connector <-> service)
  - schemas.py : external API contracts  (service <-> HTTP client)
"""

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------

class CityForecastRequest(BaseModel):
    """Query parameters for the city forecast endpoint."""

    station_code: int = Field(
        ...,
        ge=1,
        description=(
            "IMD station code. Obtain the full list from "
            "GET /api/v1/connectors/imd/stations."
        ),
        examples=[42182],
    )


class DistrictWeatherRequest(BaseModel):
    """Query parameters for district-level weather endpoints."""

    state: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="State name as used in IMD records (e.g. 'DELHI', 'KERALA')",
        examples=["KERALA"],
    )
    district: Optional[str] = Field(
        None,
        description="District name. If omitted, returns data for all districts in the state.",
        examples=["ERNAKULAM"],
    )


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------

class ConnectorStatusResponse(BaseModel):
    """Response schema for GET /api/v1/connectors/imd/status."""

    agency_code: str
    agency_name: str
    status: str
    api_key_configured: bool
    checked_at: datetime
    last_error: Optional[str] = None
    notes: Optional[str] = None
    official_portal: str = "https://api.imd.gov.in"
    api_reference: str = "https://api.imd.gov.in/public/api_reference.html"


class IMDDataResponse(BaseModel):
    """Generic response envelope for any IMD data endpoint."""

    agency: str = "IMD"
    agency_name: str = "India Meteorological Department"
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    data_source: str = Field(
        ...,
        description=(
            "'prototype' — Internally generated prototype data for the SIH MVP. "
            "Schema is production-compatible with the official IMD API. "
            "NOT real government data. "
            "'live' — Real data from the official IMD API (future integration). "
            "'cached' — Previously fetched data from the local cache."
        ),
    )
    fetched_at: datetime
    notes: Optional[str] = None


class PrototypeDataDisclaimer(BaseModel):
    """
    Included in prototype responses so consumers clearly understand
    the data is internally generated and not from the real IMD API.
    """

    is_prototype: bool = True
    mode: str = "SIH MVP Prototype"
    disclaimer: str = (
        "THIS IS INTERNALLY GENERATED PROTOTYPE DATA FOR THE SIH MVP DEMONSTRATION. "
        "It is NOT real IMD data, NOT real weather information, and MUST NOT be "
        "used for any operational, safety-critical, or public-facing decision. "
        "The connector interface is production-compatible — official IMD API "
        "integration can be enabled in the future without changing the "
        "backend architecture."
    )
    official_portal: str = "https://api.imd.gov.in"
