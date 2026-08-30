"""
AEGIS Backend - IMD Prototype Data Provider
=============================================
Provides internally generated prototype data that mirrors the schema
of real India Meteorological Department API responses.

PURPOSE:
  - Enable the complete AEGIS data pipeline to run end-to-end
    during the SIH MVP prototype without requiring any external API key.
  - Demonstrate the system architecture and data flow to evaluators.
  - Ensure the data schema is production-compatible so that official
    IMD API integration requires NO changes to routes, services, or
    the database schema.

PROTOTYPE MODE LABEL:
  All data returned by this module uses DataSource.PROTOTYPE and is
  clearly labelled in every response envelope.

LEGAL NOTICE:
  All data in this module is INTERNALLY GENERATED for demonstration
  purposes only. It is NOT real IMD data, NOT real weather information,
  and must NOT be used for any operational, safety-critical, or
  public-facing decision. This is a Smart India Hackathon prototype.
"""

from datetime import datetime, timedelta, timezone
from typing import List

from app.connectors.imd.models import (
    CurrentWeatherObservation,
    DataSource,
    DayForecast,
    CityWeatherForecast,
    DistrictRainfall,
    DistrictWarning,
    SubdivisionWarning,
    WeatherAlertSeverity,
)

# Consistent label prefix for all prototype data items
_PROTOTYPE_PREFIX = "[PROTOTYPE]"


# ---------------------------------------------------------------------------
# City Forecast — mirrors IMD cityforecast API schema (API #1)
# ---------------------------------------------------------------------------

def get_mock_city_forecast(station_code: int = 42182) -> CityWeatherForecast:
    """
    Return a prototype 7-day city forecast.
    Schema follows: https://api.imd.gov.in/public/api_reference.html#api-1
    Station 42182 is used as a label reference only — data is not real.
    """
    now = datetime.now(tz=timezone.utc)
    today_str = now.strftime("%Y-%m-%d")

    day_forecasts: List[DayForecast] = []
    forecast_texts = [
        "Partly cloudy sky",
        "Cloudy sky with light rain",
        "Generally cloudy with moderate rain",
        "Thunderstorm with lightning",
        "Partly cloudy sky",
        "Clear sky",
    ]
    for i, text in enumerate(forecast_texts, start=2):
        day_forecasts.append(
            DayForecast(
                day_label=f"Day-{i}",
                max_temp_c=round(32.0 - i * 0.5, 1),
                min_temp_c=round(24.0 - i * 0.3, 1),
                forecast_text=text,
            )
        )

    return CityWeatherForecast(
        station_code=str(station_code),
        station_name=f"{_PROTOTYPE_PREFIX} New Delhi",
        today_max_temp_c=34.2,
        today_min_temp_c=25.8,
        today_max_departure_from_normal=2.1,
        past_24hrs_rainfall_mm=0.0,
        relative_humidity_0830=72.0,
        relative_humidity_1730=48.0,
        forecast_today_max_c=35.0,
        forecast_today_min_c=26.0,
        forecast_today_text="Partly cloudy sky",
        day_forecasts=day_forecasts,
        data_date=today_str,
        source=DataSource.PROTOTYPE,
    )


# ---------------------------------------------------------------------------
# Current Weather — mirrors IMD currentweather API schema (API #7)
# ---------------------------------------------------------------------------

def get_mock_current_weather() -> List[CurrentWeatherObservation]:
    """
    Return prototype current weather observations for two stations.
    Schema follows: https://api.imd.gov.in/public/api_reference.html#api-3
    Data is internally generated — NOT real weather observations.
    """
    now = datetime.now(tz=timezone.utc)

    return [
        CurrentWeatherObservation(
            station_code="43003",
            station_name=f"{_PROTOTYPE_PREFIX} Mumbai",
            state="Maharashtra",
            district="Mumbai City",
            latitude=18.9750,
            longitude=72.8258,
            temperature_c=29.5,
            humidity_percent=88.0,
            wind_speed_kmh=25.0,
            wind_direction_deg=225.0,
            pressure_hpa=1008.2,
            rainfall_mm=15.4,
            visibility_km=6.0,
            weather_condition="Heavy rain",
            observation_time=now - timedelta(minutes=30),
            source=DataSource.PROTOTYPE,
        ),
        CurrentWeatherObservation(
            station_code="43279",
            station_name=f"{_PROTOTYPE_PREFIX} Chennai",
            state="Tamil Nadu",
            district="Chennai",
            latitude=13.0827,
            longitude=80.2707,
            temperature_c=32.1,
            humidity_percent=76.0,
            wind_speed_kmh=18.0,
            wind_direction_deg=180.0,
            pressure_hpa=1010.5,
            rainfall_mm=2.0,
            visibility_km=10.0,
            weather_condition="Partly cloudy",
            observation_time=now - timedelta(minutes=45),
            source=DataSource.PROTOTYPE,
        ),
    ]


# ---------------------------------------------------------------------------
# District Warnings — mirrors IMD districtwarning API schema (API #11)
# ---------------------------------------------------------------------------

def get_mock_district_warnings(state: str = "KERALA") -> List[DistrictWarning]:
    """
    Return prototype district-level weather warnings.
    Schema follows: https://api.imd.gov.in/public/api_reference.html#api-6
    Severity codes follow the IMD colour-code convention.
    Data is internally generated — NOT real IMD warnings.
    """
    now = datetime.now(tz=timezone.utc)

    return [
        DistrictWarning(
            state=state,
            district=f"{_PROTOTYPE_PREFIX} Ernakulam",
            warning_type="Heavy Rainfall Warning",
            severity=WeatherAlertSeverity.ORANGE,
            valid_from=now,
            valid_until=now + timedelta(hours=24),
            description=(
                "Prototype Data — Heavy to very heavy rainfall likely over "
                "the next 24 hours. This is NOT a real IMD warning."
            ),
            source=DataSource.PROTOTYPE,
        ),
        DistrictWarning(
            state=state,
            district=f"{_PROTOTYPE_PREFIX} Thiruvananthapuram",
            warning_type="Thunderstorm Warning",
            severity=WeatherAlertSeverity.YELLOW,
            valid_from=now,
            valid_until=now + timedelta(hours=12),
            description=(
                "Prototype Data — Thunderstorm with lightning possible. "
                "This is NOT a real IMD warning."
            ),
            source=DataSource.PROTOTYPE,
        ),
    ]


# ---------------------------------------------------------------------------
# District Rainfall — mirrors IMD districtrainfall API schema (API #13)
# ---------------------------------------------------------------------------

def get_mock_district_rainfall(state: str = "KERALA") -> List[DistrictRainfall]:
    """
    Return prototype district rainfall data with departure from normal.
    Schema follows: https://api.imd.gov.in/public/api_reference.html#api-5
    Data is internally generated — NOT real IMD rainfall measurements.
    """
    return [
        DistrictRainfall(
            state=state,
            district=f"{_PROTOTYPE_PREFIX} Ernakulam",
            actual_rainfall_mm=420.5,
            normal_rainfall_mm=380.0,
            departure_percent=+10.7,
            period="June 1 to date",
            data_date=datetime.now(tz=timezone.utc).strftime("%Y-%m-%d"),
            source=DataSource.PROTOTYPE,
        ),
        DistrictRainfall(
            state=state,
            district=f"{_PROTOTYPE_PREFIX} Palakkad",
            actual_rainfall_mm=210.0,
            normal_rainfall_mm=290.0,
            departure_percent=-27.6,
            period="June 1 to date",
            data_date=datetime.now(tz=timezone.utc).strftime("%Y-%m-%d"),
            source=DataSource.PROTOTYPE,
        ),
    ]


# ---------------------------------------------------------------------------
# Subdivision Warnings — mirrors IMD subdivisionwarning API schema (API #14)
# ---------------------------------------------------------------------------

def get_mock_subdivision_warnings() -> List[SubdivisionWarning]:
    """
    Return prototype subdivision-level weather warnings.
    Schema follows: https://api.imd.gov.in/public/api_reference.html#api-14
    Data is internally generated — NOT real IMD subdivision warnings.
    """
    return [
        SubdivisionWarning(
            subdivision=f"{_PROTOTYPE_PREFIX} Kerala",
            state="Kerala",
            day1_warning="Heavy Rainfall — Orange Alert",
            day2_warning="Very Heavy Rainfall — Red Alert",
            day3_warning="Heavy Rainfall — Orange Alert",
            day4_warning="Moderate Rain — Yellow Alert",
            day5_warning="Light Rain — Green",
            source=DataSource.PROTOTYPE,
        ),
    ]
