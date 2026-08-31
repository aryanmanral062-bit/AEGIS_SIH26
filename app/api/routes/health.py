"""
AEGIS Backend - Health Check Route
GET /health  ->  quick liveness probe for the API and database layer.
"""

import logging
from typing import Any, Dict

from fastapi import APIRouter, status
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from app.config.settings import get_settings
from app.database.mongodb import get_client

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    summary="Health Check",
    description=(
        "Returns the current liveness status of the AEGIS backend service "
        "and its downstream dependencies (MongoDB)."
    ),
    status_code=status.HTTP_200_OK,
)
async def health_check() -> Dict[str, Any]:
    """
    Liveness / readiness probe.

    Returns:
        - **status**: ``healthy`` when all checks pass, ``degraded`` otherwise.
        - **service**: human-readable service name.
        - **version**: application version string.
        - **database**: MongoDB connectivity status.
    """
    settings = get_settings()

    db_status = "connected"
    overall = "healthy"

    try:
        client = get_client()
        await client.admin.command("ping")
    except (ConnectionFailure, ServerSelectionTimeoutError, RuntimeError) as exc:
        logger.warning("Health check: MongoDB unavailable - %s", exc)
        db_status = "disconnected"
        overall = "degraded"

    return {
        "status": overall,
        "service": settings.app_name,
        "version": settings.app_version,
        "database": db_status,
    }

@router.get("/", tags=["Health"])
async def root_redirect():
    """Root endpoint."""
    return {"message": "Welcome to AEGIS API", "docs": "/docs", "health": "/health"}

@router.get("/live", tags=["Health"])
async def liveness_probe():
    """Kubernetes liveness probe."""
    return {"status": "alive"}

@router.get("/ready", tags=["Health"])
async def readiness_probe():
    """Kubernetes readiness probe."""
    # Basically same as health check but can be restricted just for K8s readiness
    return await health_check()
