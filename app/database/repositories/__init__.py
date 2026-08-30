"""
AEGIS Backend - Database Repositories Package
=============================================

Exports all generic and collection-specific MongoDB repositories.
"""

from app.database.repositories.base import BaseRepository
from app.database.repositories.alert_repository import AlertRepository
from app.database.repositories.rainfall_repository import RainfallRepository
from app.database.repositories.system_repository import SystemRepository
from app.database.repositories.weather_repository import WeatherRepository

__all__ = [
    "BaseRepository",
    "AlertRepository",
    "RainfallRepository",
    "SystemRepository",
    "WeatherRepository"
]
