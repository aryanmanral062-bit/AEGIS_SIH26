"""
AEGIS Backend - IMD Connector
================================
Connector for the India Meteorological Department (IMD) data source.

Official API Portal : https://api.imd.gov.in
API Reference       : https://api.imd.gov.in/public/api_reference.html

PROTOTYPE MODE (SIH MVP)
â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
This connector currently operates in Prototype Mode, serving internally
generated prototype data that mirrors the structure of real IMD API
responses. No government API key or external network access is required.

All prototype responses are clearly labelled with DataSource.PROTOTYPE
so they can never be mistaken for official government data.

Future Production Integration
â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
The connector interface (method signatures, return types, route paths,
service layer, and database schema) has been designed to remain stable
when official government APIs are integrated in the future.

To integrate the real IMD API:
  1. Set AEGIS_IMD_API_KEY in .env (register at https://api.imd.gov.in)
  2. Uncomment the TODO blocks inside each connector method
  3. No changes required to routes, services, or the database layer
"""

import logging
from typing import List, Optional

import httpx

from app.connectors.base import (
    BaseConnector,
    ConnectorHealthReport,
    ConnectorInfo,
    ConnectorStatus,
)
from app.connectors.imd.config import IMDSettings, get_imd_settings
from app.connectors.imd.models import (
    CityWeatherForecast,
    CurrentWeatherObservation,
    DataSource,
    DistrictRainfall,
    DistrictWarning,
    IMDResponse,
    SubdivisionWarning,
)
from app.connectors.mock import imd_mock

logger = logging.getLogger(__name__)


class IMDConnector(BaseConnector):
    """
    IMD Data Connector â€” Prototype Mode.

    Currently serves internally generated prototype data that mirrors
    the structure of official IMD API responses.

    Usage (managed by IMDService):
        connector = IMDConnector()
        await connector.open()        # called once at app startup
        data = await connector.get_city_forecast(42182)
        await connector.close()       # called once at app shutdown

    All public methods return an IMDResponse envelope containing:
      - success     : bool
      - data        : the domain model(s) or None
      - error       : error message string or None
      - data_source : "prototype" (SIH MVP) | "live" (future production)
      - notes       : prototype disclaimer string
    """

    def __init__(self, settings: Optional[IMDSettings] = None) -> None:
        self._settings: IMDSettings = settings or get_imd_settings()

        super().__init__(
            base_url=self._settings.imd_base_url,
            timeout_seconds=self._settings.imd_timeout_seconds,
            headers=self._settings.imd_headers,
        )

        logger.info(
            "IMDConnector initialised | api_key_configured=%s | mock_fallback=%s",
            self._settings.is_api_key_configured,
            self._settings.imd_use_mock_fallback,
        )

    # â”€â”€ BaseConnector interface â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def info(self) -> ConnectorInfo:
        return ConnectorInfo(
            agency_code="IMD",
            agency_name="India Meteorological Department",
            agency_url="https://imd.gov.in",
            api_base_url=self._settings.imd_base_url,
            data_category="Meteorological",
            description=(
                "Provides weather forecasts, real-time observations, "
                "district/subdivision warnings, rainfall data, cyclone tracks, "
                "and lightning data for the Indian subcontinent."
            ),
            requires_api_key=True,
        )

    async def get_status(self) -> ConnectorHealthReport:
        """
        Return the connector health report.

        Prototype Mode : Returns CONNECTED â€” no API key is required.
                         The connector is fully operational serving
                         internally generated prototype data.
        Live Mode      : Pings the real IMD API endpoint to verify
                         connectivity (activated when AEGIS_IMD_API_KEY
                         is configured).
        """
        status = ConnectorStatus.UNKNOWN
        last_error: Optional[str] = None
        notes: Optional[str] = None

        if not self._settings.is_api_key_configured:
            # Prototype Mode â€” connector is fully operational
            status = ConnectorStatus.CONNECTED
            notes = (
                "Prototype Mode â€” serving internally generated prototype data "
                "that mirrors the IMD API schema. No external API key required. "
                "The connector interface is production-compatible and ready for "
                "official IMD API integration when required."
            )
        else:
            # TODO: Replace the ping URL below with the actual lightweight
            #       IMD health / ping endpoint once confirmed in the API portal.
            #       For now we attempt to call cityforecast with a known station.
            try:
                await self._get("/cityforecast", params={"id": 42182})
                status = ConnectorStatus.CONNECTED
                logger.info("IMD API probe successful")
            except httpx.HTTPStatusError as exc:
                status = ConnectorStatus.DEGRADED
                last_error = f"HTTP {exc.response.status_code}: {exc.response.text[:200]}"
                logger.warning("IMD API probe returned HTTP error: %s", last_error)
            except (httpx.ConnectError, httpx.TimeoutException) as exc:
                status = ConnectorStatus.DISCONNECTED
                last_error = str(exc)
                logger.error("IMD API unreachable: %s", last_error)

        return ConnectorHealthReport(
            agency_code="IMD",
            status=status,
            checked_at=self._now_utc(),
            api_key_configured=self._settings.is_api_key_configured,
            last_error=last_error,
            notes=notes,
        )

    async def fetch_data(self, **kwargs) -> IMDResponse:
        """
        Generic fetch dispatcher.  Prefer the typed helper methods below.
        Delegates to the appropriate typed method based on the 'resource'
        keyword argument.

        Args:
            resource (str): One of:
                            "city_forecast", "current_weather",
                            "district_warnings", "district_rainfall",
                            "subdivision_warnings"
            **kwargs: Forwarded to the typed method.
        """
        resource = kwargs.pop("resource", "city_forecast")
        dispatch = {
            "city_forecast":       self.get_city_forecast,
            "current_weather":     self.get_current_weather,
            "district_warnings":   self.get_district_warnings,
            "district_rainfall":   self.get_district_rainfall,
            "subdivision_warnings": self.get_subdivision_warnings,
        }
        if resource not in dispatch:
            return IMDResponse(
                success=False,
                error=f"Unknown resource '{resource}'. "
                      f"Valid values: {list(dispatch.keys())}",
                source=DataSource.LIVE,
                fetched_at=self._now_utc(),
            )
        return await dispatch[resource](**kwargs)

    # â”€â”€ Typed public methods â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    async def get_city_forecast(
        self,
        station_code: int = 42182,
    ) -> IMDResponse:
        """
        Fetch 7-day city weather forecast.
        IMD API: GET /api/v1/cityforecast?id=<station_code>

        Args:
            station_code: IMD station code.
                          Full list at GET /api/v1/cityforecast_mapping

        Returns:
            IMDResponse containing a CityWeatherForecast or an error.
        """
        if not self._settings.is_api_key_configured:
            return self._prototype_response(
                imd_mock.get_mock_city_forecast(station_code),
                resource="City Forecast (7-Day)",
            )

        # â”€â”€ TODO: Live Integration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        # Register at https://api.imd.gov.in and set AEGIS_IMD_API_KEY.
        # Once the key is obtained, uncomment and validate the code below.
        #
        # try:
        #     response = await self._get(
        #         "/cityforecast", params={"id": station_code}
        #     )
        #     raw = response.json()
        #     # TODO: Parse raw JSON into CityWeatherForecast model.
        #     #       The field mapping follows the IMD API Reference:
        #     #       https://api.imd.gov.in/public/api_reference.html#api-1
        #     forecast = _parse_city_forecast(raw)
        #     return IMDResponse(
        #         success=True, data=forecast,
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except httpx.HTTPStatusError as exc:
        #     logger.error("IMD city forecast HTTP error: %s", exc)
        #     return IMDResponse(
        #         success=False,
        #         error=f"HTTP {exc.response.status_code}",
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except Exception as exc:
        #     logger.exception("Unexpected error in get_city_forecast")
        #     return IMDResponse(
        #         success=False, error=str(exc),
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # â”€â”€ END TODO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

        return self._prototype_response(
            imd_mock.get_mock_city_forecast(station_code),
            resource="City Forecast (7-Day)",
        )

    async def get_current_weather(self) -> IMDResponse:
        """
        Fetch current weather observations.
        IMD API: GET /api/v1/currentweather  (Station-wise Nowcast)

        Returns:
            IMDResponse containing a list of CurrentWeatherObservation.
        """
        if not self._settings.is_api_key_configured:
            return self._prototype_response(
                imd_mock.get_mock_current_weather(),
                resource="Current Weather Observations",
            )

        # â”€â”€ TODO: Live Integration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        # try:
        #     response = await self._get("/currentweather")
        #     raw = response.json()
        #     # TODO: Parse into List[CurrentWeatherObservation]
        #     return IMDResponse(
        #         success=True, data=raw,
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except Exception as exc:
        #     logger.exception("Unexpected error in get_current_weather")
        #     return IMDResponse(
        #         success=False, error=str(exc),
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # â”€â”€ END TODO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

        return self._prototype_response(
            imd_mock.get_mock_current_weather(),
            resource="Current Weather Observations",
        )

    async def get_district_warnings(
        self,
        state: Optional[str] = None,
    ) -> IMDResponse:
        """
        Fetch district-wise weather warnings.
        IMD API: GET /api/v1/districtwarning

        Args:
            state: Filter by state name (e.g. "KERALA").
                   Pass None to get all states (may be large).
        """
        if not self._settings.is_api_key_configured:
            return self._prototype_response(
                imd_mock.get_mock_district_warnings(state or "INDIA"),
                resource="District Warnings",
            )

        # â”€â”€ TODO: Live Integration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        # params = {}
        # if state:
        #     params["state"] = state
        # try:
        #     response = await self._get("/districtwarning", params=params)
        #     raw = response.json()
        #     # TODO: Parse into List[DistrictWarning]
        #     return IMDResponse(
        #         success=True, data=raw,
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except Exception as exc:
        #     logger.exception("Unexpected error in get_district_warnings")
        #     return IMDResponse(
        #         success=False, error=str(exc),
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # â”€â”€ END TODO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

        return self._prototype_response(
            imd_mock.get_mock_district_warnings(state or "INDIA"),
            resource="District Warnings",
        )

    async def get_district_rainfall(
        self,
        state: Optional[str] = None,
    ) -> IMDResponse:
        """
        Fetch district-wise rainfall data.
        IMD API: GET /api/v1/districtrainfall

        Args:
            state: Filter by state name. Pass None for all-India data.
        """
        if not self._settings.is_api_key_configured:
            return self._prototype_response(
                imd_mock.get_mock_district_rainfall(state or "INDIA"),
                resource="District Rainfall",
            )

        # â”€â”€ TODO: Live Integration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        # params = {}
        # if state:
        #     params["state"] = state
        # try:
        #     response = await self._get("/districtrainfall", params=params)
        #     raw = response.json()
        #     # TODO: Parse into List[DistrictRainfall]
        #     return IMDResponse(
        #         success=True, data=raw,
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except Exception as exc:
        #     logger.exception("Unexpected error in get_district_rainfall")
        #     return IMDResponse(
        #         success=False, error=str(exc),
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # â”€â”€ END TODO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

        return self._prototype_response(
            imd_mock.get_mock_district_rainfall(state or "INDIA"),
            resource="District Rainfall",
        )

    async def get_subdivision_warnings(self) -> IMDResponse:
        """
        Fetch subdivision-wise weather warnings.
        IMD API: GET /api/v1/subdivisionwarning
        """
        if not self._settings.is_api_key_configured:
            return self._prototype_response(
                imd_mock.get_mock_subdivision_warnings(),
                resource="Subdivision Warnings",
            )

        # â”€â”€ TODO: Live Integration â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        # try:
        #     response = await self._get("/subdivisionwarning")
        #     raw = response.json()
        #     # TODO: Parse into List[SubdivisionWarning]
        #     return IMDResponse(
        #         success=True, data=raw,
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # except Exception as exc:
        #     logger.exception("Unexpected error in get_subdivision_warnings")
        #     return IMDResponse(
        #         success=False, error=str(exc),
        #         source=DataSource.LIVE, fetched_at=self._now_utc()
        #     )
        # â”€â”€ END TODO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

        return self._prototype_response(
            imd_mock.get_mock_subdivision_warnings(),
            resource="Subdivision Warnings",
        )

    # â”€â”€ Private helpers â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def _prototype_response(self, data, resource: str = "") -> IMDResponse:
        """
        Wrap prototype data in a standard IMDResponse.

        Logs at INFO level (prototype mode is the normal operating state,
        not an error or warning condition).
        """
        logger.info(
            "IMDConnector [PROTOTYPE MODE] serving '%s' â€” "
            "internally generated data, production-compatible schema.",
            resource,
        )
        note = (
            f"PROTOTYPE DATA â€” {resource}. "
            "This connector is operating in SIH MVP Prototype Mode. "
            "Data is internally generated and follows the official IMD API schema. "
            "It is NOT real government data and must NOT be used for "
            "operational or safety-critical decisions. "
            "Official IMD API integration can be enabled in the future "
            "without changing the backend architecture."
        )
        return IMDResponse(
            success=True,
            data=data,
            source=DataSource.PROTOTYPE,
            fetched_at=self._now_utc(),
            notes=note,
        )

