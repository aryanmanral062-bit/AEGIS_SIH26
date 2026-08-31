"""
AEGIS Backend - Coordinator Workflow API
"""
from typing import Any, List
from fastapi import APIRouter, Depends
from app.schemas.response import ServiceResponse
from app.auth.schemas import ApprovalAction, AuditLogCreate
from app.auth.dependencies import get_auth_service, get_current_user, RequireRole
from app.auth.constants import Roles
from app.services.auth_service import AuthService

router = APIRouter(tags=["Coordinator Workflow & Audit"])

@router.post("/plans/{plan_id}/review", response_model=ServiceResponse[Any])
async def review_relocation_plan(
    plan_id: str,
    action: ApprovalAction,
    service: AuthService = Depends(get_auth_service),
    current_user: dict = Depends(RequireRole([Roles.STATE_COORDINATOR, Roles.NATIONAL_COORDINATOR]))
):
    """Approve, Reject, or Cancel a relocation plan."""
    return await service.approve_plan(plan_id, action, current_user)

@router.get("/audit/logs", response_model=ServiceResponse[List[Any]])
async def get_audit_logs(
    service: AuthService = Depends(get_auth_service),
    current_user: dict = Depends(RequireRole([Roles.SUPER_ADMIN, Roles.NATIONAL_COORDINATOR]))
):
    """Retrieve immutable audit logs."""
    return await service.get_audit_logs()
