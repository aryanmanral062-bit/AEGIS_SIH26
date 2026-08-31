from fastapi import Depends
from app.database.repositories.weather_repository import WeatherRepository
from app.api.dependencies.repositories import get_weather_repository
from app.services.weather_service import WeatherService

def get_weather_service(
    repo: WeatherRepository = Depends(get_weather_repository)
) -> WeatherService:
    return WeatherService(repo)
