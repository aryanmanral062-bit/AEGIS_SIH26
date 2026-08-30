"""
AEGIS Backend - IMD Service Layer
====================================
Orchestrates calls to IMDConnector and applies AEGIS-specific
business logic on top of the raw connector data.

The service is the boundary between the API (routes) layer and the
data access (connector) layer.  Routes should NEVER call a connector
directly — all calls go through a service.

Responsibilities:
  - Manage the IMDConnector lifecycle (singleton per app instance)
  - Enrich / transform raw connector responses for the API layer
  - Apply any disaster-intelligence-specific filtering or scoring
    (full scoring logic belongs to the AI module in later modules)
"""

import logging
from typing import Optional

from app.connectors.imd.connector import IMDConnector
from app.connectors.imd.models import IMDResponse
from app.connectors.base import ConnectorHealthReport

logger = logging.getLogger(__name__)


class IMDService:
    """
    Service class that wraps IMDConnector with AEGIS business logic.

    Lifecycle:
      - Created once at application startup (see main.py lifespan)
      - Injected into routes via FastAPI Depends()
      - Connector HTTP client opened/closed with the app lifecycle
    """

    def __init__(self) -> None:
        self._connector = IMDConnector()
        logger.info("IMDService initialised")

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def startup(self) -> None:
        """Open the connector HTTP client. Called at app startup."""
        await self._connector.open()
        logger.info("IMDService startup complete")

    async def shutdown(self) -> None:
        """Close the connector HTTP client. Called at app shutdown."""
        await self._connector.close()
        logger.info("IMDService shutdown complete")

    # ── Status ────────────────────────────────────────────────────────────────

    async def get_connector_status(self) -> ConnectorHealthReport:
        """Return the IMD connector health report."""
        report = await self._connector.get_status()
        logger.debug("IMD connector status: %s", report.status)
        return report

    # ── City Forecast ─────────────────────────────────────────────────────────

    async def get_city_forecast(self, station_code: int = 42182) -> IMDResponse:
        """
        Retrieve 7-day city weather forecast for a given IMD station code.

        Args:
            station_code: IMD station code.
                          Default 42182 = New Delhi.

        Returns:
            IMDResponse with CityWeatherForecast data.
        """
        logger.info("IMDService.get_city_forecast station_code=%s", station_code)
        return await self._connector.get_city_forecast(station_code)

    # ── Current Weather ───────────────────────────────────────────────────────

    async def get_current_weather(self) -> IMDResponse:
        """
        Retrieve current weather observations from IMD surface stations.

        Returns:
            IMDResponse with a list of CurrentWeatherObservation.
        """
        logger.info("IMDService.get_current_weather")
        return await self._connector.get_current_weather()

    # ── Warnings ──────────────────────────────────────────────────────────────

    async def get_district_warnings(
        self, state: Optional[str] = None
    ) -> IMDResponse:
        """
        Retrieve district-wise weather warnings.

        This is the most disaster-relevant IMD data for AEGIS —
        orange/red warnings trigger downstream AI risk assessment
        in future modules.

        Args:
            state: Optional state name filter (e.g. "KERALA").
        """
        logger.info("IMDService.get_district_warnings state=%s", state)
        return await self._connector.get_district_warnings(state)

    async def get_subdivision_warnings(self) -> IMDResponse:
        """
        Retrieve meteorological subdivision-level weather warnings.
        Covers all 36 IMD subdivisions across India.
        """
        logger.info("IMDService.get_subdivision_warnings")
        return await self._connector.get_subdivision_warnings()

    # ── Rainfall ─────────────────────────────────────────────────────────────

    async def get_district_rainfall(
        self, state: Optional[str] = None
    ) -> IMDResponse:
        """
        Retrieve district-wise cumulative rainfall data.

        High departure-from-normal values flag potential flood risk
        and will feed the AEGIS AI scoring module in Module 3+.

        Args:
            state: Optional state name filter.
        """
        logger.info("IMDService.get_district_rainfall state=%s", state)
        return await self._connector.get_district_rainfall(state)
