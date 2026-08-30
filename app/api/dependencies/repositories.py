"""
AEGIS Backend - Repository Dependencies
=======================================

Provides FastAPI Depends() injectables for database repositories.
"""

from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.mongodb import get_database
from app.database.repositories.alert_repository import AlertRepository
from app.database.repositories.rainfall_repository import RainfallRepository
from app.database.repositories.system_repository import SystemRepository
from app.database.repositories.weather_repository import WeatherRepository


def get_alert_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> AlertRepository:
    return AlertRepository(db)

def get_rainfall_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> RainfallRepository:
    return RainfallRepository(db)

def get_system_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> SystemRepository:
    return SystemRepository(db)

def get_weather_repository(db: AsyncIOMotorDatabase = Depends(get_database)) -> WeatherRepository:
    return WeatherRepository(db)
