"""
AEGIS Backend - Abstract Base Connector
========================================
Defines the common interface every agency connector MUST implement.
All connectors (IMD, CWC, NRSC, NDEM, Census, PWD) inherit from
BaseConnector, ensuring:
  - A uniform public API across all data sources
  - Shared HTTP client lifecycle management
  - Consistent status reporting and error handling
  - Easy addition of future agencies with zero changes to the calling code
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional

import httpx
from pydantic import BaseModel


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Connector status enumeration
# ---------------------------------------------------------------------------

class ConnectorStatus(str, Enum):
    """Lifecycle / reachability state of an agency connector."""

    CONNECTED   = "connected"
    DISCONNECTED = "disconnected"
    DEGRADED    = "degraded"    # reachable but returning errors / partial data
    UNKNOWN     = "unknown"     # not yet probed


# ---------------------------------------------------------------------------
# Connector metadata model
# ---------------------------------------------------------------------------

class ConnectorInfo(BaseModel):
    """Static metadata about an agency connector."""

    agency_code: str          # e.g. "IMD"
    agency_name: str          # e.g. "India Meteorological Department"
    agency_url: str           # Official website
    api_base_url: str         # Base URL for API calls
    data_category: str        # e.g. "Meteorological"
    description: str
    requires_api_key: bool = True
    module: str = "Module 2"


class ConnectorHealthReport(BaseModel):
    """Runtime health snapshot returned by every connector's get_status()."""

    agency_code: str
    status: ConnectorStatus
    checked_at: datetime
    api_key_configured: bool
    last_error: Optional[str] = None
    notes: Optional[str] = None


# ---------------------------------------------------------------------------
# Abstract base connector
# ---------------------------------------------------------------------------

class BaseConnector(ABC):
    """
    Abstract base class for all AEGIS agency data connectors.

    Subclasses MUST implement:
      - info()           : return ConnectorInfo metadata
      - get_status()     : probe the upstream API and return ConnectorHealthReport
      - fetch_data()     : generic data fetch (agency-specific kwargs)

    Subclasses INHERIT:
      - http_client      : a shared, pre-configured httpx.AsyncClient
      - _get()           : safe HTTP GET wrapper with timeout & error logging
      - _post()          : safe HTTP POST wrapper
    """

    def __init__(
        self,
        base_url: str,
        timeout_seconds: int = 30,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = httpx.Timeout(timeout_seconds)
        self._headers = headers or {}
        self._client: Optional[httpx.AsyncClient] = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    async def open(self) -> None:
        """Initialise the shared HTTP client. Call once at startup."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self._base_url,
                timeout=self._timeout,
                headers=self._headers,
                follow_redirects=True,
            )
            logger.debug("%s HTTP client opened", self.__class__.__name__)

    async def close(self) -> None:
        """Cleanly close the HTTP client. Call once at shutdown."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None
            logger.debug("%s HTTP client closed", self.__class__.__name__)

    # ── Abstract interface ────────────────────────────────────────────────────

    @abstractmethod
    def info(self) -> ConnectorInfo:
        """Return static metadata about this connector."""

    @abstractmethod
    async def get_status(self) -> ConnectorHealthReport:
        """Probe the upstream API and return a health report."""

    @abstractmethod
    async def fetch_data(self, **kwargs: Any) -> Any:
        """
        Generic data fetch.  Each connector overrides this with
        agency-specific parameters.
        """

    # ── Protected HTTP helpers ─────────────────────────────────────────────────

    async def _get(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> httpx.Response:
        """
        Perform a GET request and return the raw httpx Response.
        Raises httpx.HTTPError on transport-level failure.
        """
        if self._client is None:
            raise RuntimeError(
                f"{self.__class__.__name__}: HTTP client not initialised. "
                "Call open() before making requests."
            )
        logger.debug("GET %s%s params=%s", self._base_url, path, params)
        response = await self._client.get(path, params=params)
        response.raise_for_status()
        return response

    async def _post(
        self,
        path: str,
        json: Optional[Dict[str, Any]] = None,
    ) -> httpx.Response:
        """Perform a POST request and return the raw httpx Response."""
        if self._client is None:
            raise RuntimeError(
                f"{self.__class__.__name__}: HTTP client not initialised."
            )
        logger.debug("POST %s%s", self._base_url, path)
        response = await self._client.post(path, json=json)
        response.raise_for_status()
        return response

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _now_utc() -> datetime:
        """Return current UTC timestamp (timezone-aware)."""
        return datetime.now(tz=timezone.utc)
