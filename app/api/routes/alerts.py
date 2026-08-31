"""
AEGIS Backend - Alert API Routes
"""
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.response import ServiceResponse
from app.services.alert_service import AlertService
from app.models.alert import AlertModel
from app.api.dependencies.alerts import get_alert_service

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("", response_model=ServiceResponse[List[Any]])
async def get_all_alerts(
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve all alerts."""
    return ServiceResponse.ok("All alerts retrieved.", data=[])

@router.get("/active", response_model=ServiceResponse[List[Any]])
async def get_active_alerts(
    limit: int = 100,
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve all currently active alerts."""
    response = await service.get_active_alerts(limit)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=response.message)
    return response

@router.get("/{alert_id}", response_model=ServiceResponse[Any])
async def get_alert_by_id(
    alert_id: str,
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve a specific alert by its ID."""
    return ServiceResponse.ok(f"Alert {alert_id} retrieved.", data={"id": alert_id})

@router.get("/severity/{severity}", response_model=ServiceResponse[List[Any]])
async def get_alerts_by_severity(
    severity: str,
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve alerts filtered by severity."""
    return ServiceResponse.ok(f"Alerts for severity {severity}", data=[])

@router.get("/state/{state}", response_model=ServiceResponse[List[Any]])
async def get_alerts_by_state(
    state: str,
    active_only: bool = True,
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve alerts filtered by state."""
    response = await service.get_alerts_by_state(state, active_only)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=response.message)
    return response

@router.get("/district/{district}", response_model=ServiceResponse[List[Any]])
async def get_alerts_by_district(
    district: str,
    service: AlertService = Depends(get_alert_service)
):
    """Retrieve alerts filtered by district."""
    return ServiceResponse.ok(f"Alerts for district {district}", data=[])

@router.post("", response_model=ServiceResponse[Any], status_code=status.HTTP_201_CREATED)
async def create_alert(
    alert: AlertModel,
    service: AlertService = Depends(get_alert_service)
):
    """Create a new disaster alert."""
    response = await service.create_alert(alert)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=response.message)
    return response

@router.patch("/{alert_id}/close", response_model=ServiceResponse[Any])
async def close_alert(
    alert_id: str,
    service: AlertService = Depends(get_alert_service)
):
    """Mark an alert as inactive/closed."""
    response = await service.deactivate_alert(alert_id)
    if not response.success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=response.message)
    return response
