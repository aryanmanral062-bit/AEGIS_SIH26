"""
AEGIS Backend - Database Models Package
=======================================

Exports all Pydantic domain models that define the schema for
MongoDB collections.
"""

from app.models.alert import AlertModel, AlertCreate, AlertResponse
from app.models.audit import AuditModel, AuditCreate, AuditResponse
from app.models.district import DistrictModel, DistrictCreate, DistrictResponse
from app.models.rainfall import RainfallModel, RainfallCreate, RainfallResponse
from app.models.system import SystemStatusModel, SystemStatusResponse, ConnectorStatus
from app.models.weather import WeatherModel, WeatherCreate, WeatherResponse
from app.models.risk import RiskAssessmentModel, RiskCalculateRequest

__all__ = [
    "AlertModel", "AlertCreate", "AlertResponse",
    "AuditModel", "AuditCreate", "AuditResponse",
    "DistrictModel", "DistrictCreate", "DistrictResponse",
    "RainfallModel", "RainfallCreate", "RainfallResponse",
    "SystemStatusModel", "SystemStatusResponse", "ConnectorStatus",
    "WeatherModel", "WeatherCreate", "WeatherResponse", "RiskAssessmentModel", "RiskCalculateRequest"
]
