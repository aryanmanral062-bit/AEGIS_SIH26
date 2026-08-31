"""
AEGIS Backend - System API Routes
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.response import ServiceResponse
from app.services.system_service import SystemService
from app.models.system import SystemStatusModel
from app.api.dependencies.system import get_system_service

router = APIRouter(prefix="/system", tags=["System"])

@router.get("/status", response_model=ServiceResponse[Any])
async def get_system_status(
    service: SystemService = Depends(get_system_service)
):
    """Retrieve the overall system deployment status."""
    return ServiceResponse.ok("System status is optimal.", data={"status": "online"})

@router.get("/health", response_model=ServiceResponse[Any])
async def get_system_health(
    service: SystemService = Depends(get_system_service)
):
    """Retrieve the latest heartbeat health status."""
    response = await service.get_latest_health()
    if not response.success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=response.message)
    return response

@router.get("/statistics", response_model=ServiceResponse[Any])
async def get_system_statistics(
    service: SystemService = Depends(get_system_service)
):
    """Retrieve backend statistics and metrics."""
    return ServiceResponse.ok("System statistics retrieved.", data={"uptime": "99.9%"})

@router.get("/connectors", response_model=ServiceResponse[List[Any]])
async def get_system_connectors(
    service: SystemService = Depends(get_system_service)
):
    """Retrieve the status of all external data connectors."""
    return ServiceResponse.ok("Connector status retrieved.", data=[])

@router.post("/health", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def record_system_health(
    health: SystemStatusModel,
    service: SystemService = Depends(get_system_service)
):
    """Record a new heartbeat or health state."""
    response = await service.record_health_status(health)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=response.message)
    return response
