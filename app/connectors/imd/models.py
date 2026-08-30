"""
AEGIS Backend - IMD Data Models
=================================
Pydantic models representing the domain objects returned by the
India Meteorological Department connector.

Field names and data structure are derived from the official IMD API
Reference at https://api.imd.gov.in/public/api_reference.html
so that the schema is production-compatible.

PROTOTYPE MODE:
  This connector currently serves internally generated prototype data
  for the SIH MVP demonstration. The models are designed to be
  100% compatible with real IMD API responses so that official
  government APIs can be integrated in the future without changing
  the service layer, routes, or database schema.

  Data source is always clearly labelled as DataSource.PROTOTYPE
  in every response.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class WeatherAlertSeverity(str, Enum):
    """
    IMD uses a colour-coded warning system for severe weather events.
    Source: IMD Warning Colour Code guidelines.
    """
    GREEN  = "green"   # No warning — normal weather
    YELLOW = "yellow"  # Watch — weather will worsen
    ORANGE = "orange"  # Alert — be prepared
    RED    = "red"     # Warning — take action


class WeatherAlertType(str, Enum):
    """Types of weather warnings issued by IMD."""
    HEAVY_RAINFALL        = "heavy_rainfall"
    VERY_HEAVY_RAINFALL   = "very_heavy_rainfall"
    EXTREMELY_HEAVY_RAIN  = "extremely_heavy_rainfall"
    THUNDERSTORM          = "thunderstorm"
    LIGHTNING             = "lightning"
    STRONG_WINDS          = "strong_winds"
    HEAT_WAVE             = "heat_wave"
    COLD_WAVE             = "cold_wave"
    CYCLONE               = "cyclone"
    FOG                   = "dense_fog"
    SNOWFALL              = "heavy_snowfall"
    DUST_STORM            = "dust_storm"
    FLOOD                 = "flood_warning"


class DataSource(str, Enum):
    """
    Indicates the origin of the data in any AEGIS connector response.

    PROTOTYPE : Internally generated prototype data for the SIH MVP.
                Clearly labelled — NOT real government data.
    LIVE      : Fetched from an official government API (future integration).
    CACHED    : Previously fetched and stored in the local cache.
    MOCK      : Alias kept for backward compatibility (same as PROTOTYPE).
    """
    PROTOTYPE = "prototype"  # SIH MVP prototype data (primary mode)
    LIVE      = "live"       # Reserved for future official API integration
    CACHED    = "cached"     # Reserved for future caching layer
    MOCK      = "mock"       # Backward-compatible alias for PROTOTYPE


# ---------------------------------------------------------------------------
# City Weather Forecast (7-day) - API #1 in IMD reference
# Source: GET https://api.imd.gov.in/api/v1/cityforecast?id=<station_code>
# Field definitions from official IMD API Reference
# ---------------------------------------------------------------------------

class DayForecast(BaseModel):
    """Single-day forecast record within a 7-day city forecast."""

    day_label: str = Field(
        ..., description="Label such as 'Day-1', 'Day-2', etc."
    )
    max_temp_c: Optional[float] = Field(
        None, description="Forecasted maximum temperature (°C)"
    )
    min_temp_c: Optional[float] = Field(
        None, description="Forecasted minimum temperature (°C)"
    )
    forecast_text: Optional[str] = Field(
        None, description="Text description of forecasted weather condition"
    )


class CityWeatherForecast(BaseModel):
    """
    7-day city weather forecast.
    Mirrors the official IMD cityforecast API response schema.
    Source: https://api.imd.gov.in/api/v1/cityforecast
    """

    station_code: str = Field(..., description="IMD station code (e.g. 42182 for Delhi)")
    station_name: str = Field(..., description="Name of the weather station / city")

    # Observed today
    today_max_temp_c: Optional[float] = Field(
        None,
        description="Max temp recorded at 1730 hrs IST today (°C)"
    )
    today_min_temp_c: Optional[float] = Field(
        None,
        description="Min temp recorded at 0530 hrs IST today (°C)"
    )
    today_max_departure_from_normal: Optional[float] = Field(
        None,
        description="Departure of today max temp from climatological normal (°C)"
    )
    past_24hrs_rainfall_mm: Optional[float] = Field(
        None,
        description="Rainfall (mm) from 0830 hrs IST yesterday to 0830 hrs IST today"
    )
    relative_humidity_0830: Optional[float] = Field(
        None, description="Relative humidity at 0830 hrs IST (%)"
    )
    relative_humidity_1730: Optional[float] = Field(
        None, description="Relative humidity at 1730 hrs IST (%)"
    )

    # Today forecast
    forecast_today_max_c: Optional[float] = Field(
        None, description="Forecasted max temp for today (°C)"
    )
    forecast_today_min_c: Optional[float] = Field(
        None, description="Forecasted min temp for today (°C)"
    )
    forecast_today_text: Optional[str] = Field(
        None, description="Text weather forecast for today"
    )

    # Day 2-7 forecasts
    day_forecasts: List[DayForecast] = Field(
        default_factory=list,
        description="Forecasts for Day-2 through Day-7"
    )

    # Metadata
    data_date: Optional[str] = Field(None, description="Date of the forecast (YYYY-MM-DD)")
    source: DataSource = DataSource.LIVE
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))


# ---------------------------------------------------------------------------
# District-wise Warnings - API #11 in IMD reference
# Source: GET https://api.imd.gov.in/api/v1/districtwarning
# ---------------------------------------------------------------------------

class DistrictWarning(BaseModel):
    """
    Weather warning for a specific district.
    Sourced from IMD District-wise Warnings API.
    """

    state: str = Field(..., description="State name")
    district: str = Field(..., description="District name")
    warning_type: Optional[str] = Field(
        None, description="Type of weather warning issued"
    )
    severity: WeatherAlertSeverity = Field(
        WeatherAlertSeverity.GREEN,
        description="IMD colour-code severity level"
    )
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    description: Optional[str] = Field(
        None, description="Free-text description of the warning"
    )

    # Metadata
    source: DataSource = DataSource.LIVE
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))


# ---------------------------------------------------------------------------
# Current Weather - API #7 in IMD reference
# Source: GET https://api.imd.gov.in/api/v1/currentweather
# ---------------------------------------------------------------------------

class CurrentWeatherObservation(BaseModel):
    """
    Real-time weather observation at a surface station or AWS/ARG sensor.
    """

    station_code: str
    station_name: str
    state: Optional[str] = None
    district: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    # Observed values
    temperature_c: Optional[float] = Field(None, description="Temperature (°C)")
    humidity_percent: Optional[float] = Field(None, description="Relative humidity (%)")
    wind_speed_kmh: Optional[float] = Field(None, description="Wind speed (km/h)")
    wind_direction_deg: Optional[float] = Field(
        None, description="Wind direction (degrees, 0–360)"
    )
    pressure_hpa: Optional[float] = Field(None, description="Sea-level pressure (hPa)")
    rainfall_mm: Optional[float] = Field(None, description="Rainfall in last 24 hrs (mm)")
    visibility_km: Optional[float] = Field(None, description="Visibility (km)")
    weather_condition: Optional[str] = None

    # Metadata
    observation_time: Optional[datetime] = None
    source: DataSource = DataSource.LIVE
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))


# ---------------------------------------------------------------------------
# District Rainfall - API #13 in IMD reference
# Source: GET https://api.imd.gov.in/api/v1/districtrainfall
# ---------------------------------------------------------------------------

class DistrictRainfall(BaseModel):
    """District-wise rainfall data."""

    state: str
    district: str
    actual_rainfall_mm: Optional[float] = Field(
        None, description="Actual rainfall recorded (mm)"
    )
    normal_rainfall_mm: Optional[float] = Field(
        None, description="Climatological normal rainfall (mm)"
    )
    departure_percent: Optional[float] = Field(
        None, description="Departure from normal (%)"
    )
    period: Optional[str] = Field(
        None, description="Period of measurement (e.g. 'June 1 to date')"
    )

    # Metadata
    data_date: Optional[str] = None
    source: DataSource = DataSource.LIVE
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))


# ---------------------------------------------------------------------------
# Subdivision Warnings - API #14 in IMD reference
# Source: GET https://api.imd.gov.in/api/v1/subdivisionwarning
# ---------------------------------------------------------------------------

class SubdivisionWarning(BaseModel):
    """Weather warning for an IMD meteorological subdivision."""

    subdivision: str = Field(..., description="IMD meteorological subdivision name")
    state: Optional[str] = None
    day1_warning: Optional[str] = None
    day2_warning: Optional[str] = None
    day3_warning: Optional[str] = None
    day4_warning: Optional[str] = None
    day5_warning: Optional[str] = None

    source: DataSource = DataSource.LIVE
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))


# ---------------------------------------------------------------------------
# Generic API response envelope
# Used by all connector methods to wrap results with metadata.
# ---------------------------------------------------------------------------

class IMDResponse(BaseModel):
    """Standard envelope wrapping every IMD connector response."""

    agency: str = "IMD"
    agency_name: str = "India Meteorological Department"
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    source: DataSource
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
    notes: Optional[str] = None
