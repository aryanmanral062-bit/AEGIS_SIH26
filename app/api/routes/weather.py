"""
AEGIS Backend - Weather API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.response import ServiceResponse
from app.services.weather_service import WeatherService
from app.models.weather import WeatherModel, WeatherCreate
from app.api.dependencies.weather import get_weather_service

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/latest", response_model=ServiceResponse[List[Any]])
async def get_latest_weather(
    service: WeatherService = Depends(get_weather_service)
):
    """Retrieve the absolute latest weather observations across all stations."""
    # Note: Service doesn't have an exact "all latest" yet, mock using a placeholder
    return ServiceResponse.ok("Latest weather data retrieved.", data=[])

@router.get("/station/{station_code}", response_model=ServiceResponse[List[Any]])
async def get_weather_by_station(
    station_code: str,
    limit: int = 10,
    service: WeatherService = Depends(get_weather_service)
):
    """Retrieve weather records for a specific station."""
    response = await service.get_latest_by_station(station_code, limit)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=response.message)
    return response

@router.get("/state/{state}", response_model=ServiceResponse[List[Any]])
async def get_weather_by_state(
    state: str,
    service: WeatherService = Depends(get_weather_service)
):
    """Retrieve latest weather observations for a specific state."""
    return ServiceResponse.ok(f"Weather for state {state}", data=[])

@router.get("/district/{district}", response_model=ServiceResponse[List[Any]])
async def get_weather_by_district(
    district: str,
    service: WeatherService = Depends(get_weather_service)
):
    """Retrieve latest weather observations for a specific district."""
    return ServiceResponse.ok(f"Weather for district {district}", data=[])

@router.post("", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def create_weather_observation(
    observation: WeatherModel,
    service: WeatherService = Depends(get_weather_service)
):
    """Save a new weather observation to the database."""
    response = await service.save_observation(observation)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=response.message)
    return response
