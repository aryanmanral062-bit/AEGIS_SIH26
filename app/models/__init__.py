"""
AEGIS Backend - Database Models Package
=======================================

Exports all Pydantic domain models that define the schema for
MongoDB collections.
"""

from app.models.alert import WeatherAlert, AlertSeverity, AlertType
from app.models.audit import AuditLog, ActionType
from app.models.district import DistrictProfile, RiskLevel
from app.models.rainfall import DistrictRainfallRecord
from app.models.system import SystemHealth
from app.models.weather import WeatherObservation

__all__ = [
    "WeatherAlert",
    "AlertSeverity",
    "AlertType",
    "AuditLog",
    "ActionType",
    "DistrictProfile",
    "RiskLevel",
    "DistrictRainfallRecord",
    "SystemHealth",
    "WeatherObservation"
]
