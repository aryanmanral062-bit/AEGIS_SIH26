"""
AEGIS Backend - IMD API Routes
================================
FastAPI router exposing all IMD connector endpoints under the prefix:
  /api/v1/connectors/imd/

All routes follow REST conventions and use FastAPI dependency injection
to receive a shared IMDService instance (no service instantiation in
route handlers — that is the service layer's responsibility).

Endpoints (Module 2):
  GET  /api/v1/connectors/imd/status              Connector health
  GET  /api/v1/connectors/imd/forecast/city       7-day city forecast
  GET  /api/v1/connectors/imd/weather/current     Current weather obs.
  GET  /api/v1/connectors/imd/warnings/district   District-wise warnings
  GET  /api/v1/connectors/imd/warnings/subdivision Subdivision warnings
  GET  /api/v1/connectors/imd/rainfall/district   District rainfall
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.connectors.imd.schemas import ConnectorStatusResponse, IMDDataResponse
from app.services.imd_service import IMDService
from app.api.dependencies.imd import get_imd_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/connectors/imd",
    tags=["IMD — India Meteorological Department"],
)


# ---------------------------------------------------------------------------
# Connector Status
# ---------------------------------------------------------------------------

@router.get(
    "/status",
    response_model=ConnectorStatusResponse,
    summary="IMD Connector Status",
    description=(
        "Returns the health and configuration status of the IMD connector. "
        "Indicates whether the official IMD API key is configured and "
        "whether the upstream API is reachable."
    ),
    status_code=status.HTTP_200_OK,
)
async def connector_status(
    service: IMDService = Depends(get_imd_service),
) -> ConnectorStatusResponse:
    report = await service.get_connector_status()
    return ConnectorStatusResponse(
        agency_code=report.agency_code,
        agency_name="India Meteorological Department",
        status=report.status.value,
        api_key_configured=report.api_key_configured,
        checked_at=report.checked_at,
        last_error=report.last_error,
        notes=report.notes,
    )


# ---------------------------------------------------------------------------
# City Forecast (7-Day)
# ---------------------------------------------------------------------------

@router.get(
    "/forecast/city",
    response_model=IMDDataResponse,
    summary="City Weather Forecast — 7 Days",
    description=(
        "Returns a 7-day weather forecast for a given IMD station code. "
        "**Source:** IMD API — GET /api/v1/cityforecast  "
        "**API Reference:** https://api.imd.gov.in/public/api_reference.html  \n\n"
        "> **Note:** Returns mock data when `AEGIS_IMD_API_KEY` is not set. "
        "Mock data is clearly labelled and must NOT be used for real decisions."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_city_forecast(
    station_code: int = Query(
        default=42182,
        ge=1,
        description=(
            "IMD station code. "
            "Obtain the full mapping from: "
            "https://api.imd.gov.in/api/v1/cityforecast_mapping"
        ),
        examples={
            "New Delhi": {"value": 42182},
            "Mumbai": {"value": 43003},
        },
    ),
    service: IMDService = Depends(get_imd_service),
) -> IMDDataResponse:
    logger.info("GET /forecast/city station_code=%s", station_code)
    result = await service.get_city_forecast(station_code)
    return IMDDataResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        data_source=result.source.value,
        fetched_at=result.fetched_at,
        notes=result.notes,
    )


# ---------------------------------------------------------------------------
# Current Weather Observations
# ---------------------------------------------------------------------------

@router.get(
    "/weather/current",
    response_model=IMDDataResponse,
    summary="Current Weather Observations",
    description=(
        "Returns real-time weather observations from IMD surface stations.  \n"
        "**Source:** IMD API — GET /api/v1/currentweather (Station-wise Nowcast)  \n"
        "**API Reference:** https://api.imd.gov.in/public/api_reference.html  \n\n"
        "> Returns mock data when `AEGIS_IMD_API_KEY` is not configured."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_current_weather(
    service: IMDService = Depends(get_imd_service),
) -> IMDDataResponse:
    logger.info("GET /weather/current")
    result = await service.get_current_weather()
    return IMDDataResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        data_source=result.source.value,
        fetched_at=result.fetched_at,
        notes=result.notes,
    )


# ---------------------------------------------------------------------------
# District-wise Warnings
# ---------------------------------------------------------------------------

@router.get(
    "/warnings/district",
    response_model=IMDDataResponse,
    summary="District-wise Weather Warnings",
    description=(
        "Returns active weather warnings at the district level.  \n"
        "**Source:** IMD API — GET /api/v1/districtwarning  \n"
        "**API Reference:** https://api.imd.gov.in/public/api_reference.html  \n\n"
        "This is the primary AEGIS input for disaster risk detection. "
        "Orange/Red warnings trigger downstream AI assessment in Module 3+.  \n\n"
        "> Returns mock data when `AEGIS_IMD_API_KEY` is not configured."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_district_warnings(
    state: Optional[str] = Query(
        default=None,
        description="Filter by state name (e.g. 'KERALA', 'ODISHA'). "
                    "Omit to get warnings for all states.",
        examples={
            "Kerala": {"value": "KERALA"},
            "Odisha": {"value": "ODISHA"},
        },
    ),
    service: IMDService = Depends(get_imd_service),
) -> IMDDataResponse:
    logger.info("GET /warnings/district state=%s", state)
    result = await service.get_district_warnings(state)
    return IMDDataResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        data_source=result.source.value,
        fetched_at=result.fetched_at,
        notes=result.notes,
    )


# ---------------------------------------------------------------------------
# Subdivision Warnings
# ---------------------------------------------------------------------------

@router.get(
    "/warnings/subdivision",
    response_model=IMDDataResponse,
    summary="Subdivision-wise Weather Warnings (5-Day)",
    description=(
        "Returns 5-day weather warnings for all 36 IMD meteorological subdivisions.  \n"
        "**Source:** IMD API — GET /api/v1/subdivisionwarning  \n"
        "**API Reference:** https://api.imd.gov.in/public/api_reference.html  \n\n"
        "> Returns mock data when `AEGIS_IMD_API_KEY` is not configured."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_subdivision_warnings(
    service: IMDService = Depends(get_imd_service),
) -> IMDDataResponse:
    logger.info("GET /warnings/subdivision")
    result = await service.get_subdivision_warnings()
    return IMDDataResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        data_source=result.source.value,
        fetched_at=result.fetched_at,
        notes=result.notes,
    )


# ---------------------------------------------------------------------------
# District Rainfall
# ---------------------------------------------------------------------------

@router.get(
    "/rainfall/district",
    response_model=IMDDataResponse,
    summary="District-wise Rainfall Data",
    description=(
        "Returns cumulative district-wise rainfall with normal and departure values.  \n"
        "**Source:** IMD API — GET /api/v1/districtrainfall  \n"
        "**API Reference:** https://api.imd.gov.in/public/api_reference.html  \n\n"
        "Districts with high positive departure from normal are prioritised "
        "for flood risk scoring in the AEGIS AI module.  \n\n"
        "> Returns mock data when `AEGIS_IMD_API_KEY` is not configured."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_district_rainfall(
    state: Optional[str] = Query(
        default=None,
        description="Filter by state name. Omit for all-India data.",
    ),
    service: IMDService = Depends(get_imd_service),
) -> IMDDataResponse:
    logger.info("GET /rainfall/district state=%s", state)
    result = await service.get_district_rainfall(state)
    return IMDDataResponse(
        success=result.success,
        data=result.data,
        error=result.error,
        data_source=result.source.value,
        fetched_at=result.fetched_at,
        notes=result.notes,
    )
