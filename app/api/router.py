"""
AEGIS Backend - Main API Router
===============================
Aggregates all individual feature routers into a single master router.
"""
from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.weather import router as weather_router
from app.api.routes.rainfall import router as rainfall_router
from app.api.routes.alerts import router as alerts_router
from app.api.routes.system import router as system_router
from app.api.routes.database import router as database_router
from app.api.routes.risk import router as risk_router
from app.api.routes.shelters import router as shelters_router
from app.api.routes.evaluation import router as evaluation_router
from app.api.routes.relocation import router as relocation_router
from app.api.routes.reassessment import router as reassessment_router
from app.api.routes.auth import router as auth_router
from app.api.routes.workflows import router as workflow_router
from app.api.routes.notifications import router as notification_router
# Include existing IMD router if it exists, safely
try:
    from app.api.routes.imd import router as imd_router
    has_imd = True
except ImportError:
    has_imd = False

# Versioned API Router
api_router = APIRouter(prefix="/api/v1")

# Attach feature routers to /api/v1
api_router.include_router(weather_router)
api_router.include_router(rainfall_router)
api_router.include_router(alerts_router)
api_router.include_router(system_router)
api_router.include_router(database_router)
api_router.include_router(risk_router)
api_router.include_router(shelters_router)
api_router.include_router(evaluation_router)
api_router.include_router(relocation_router)
api_router.include_router(reassessment_router)
api_router.include_router(auth_router)
api_router.include_router(workflow_router)
api_router.include_router(notification_router)

if has_imd:
    api_router.include_router(imd_router)

# Health router is typically attached at root, not versioned
root_router = APIRouter()
root_router.include_router(health_router)
root_router.include_router(api_router)
