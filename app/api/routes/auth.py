"""
AEGIS Backend - Auth & Users API
"""
from typing import Any
from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.response import ServiceResponse
from app.auth.schemas import Token, UserCreate, UserRead
from app.auth.dependencies import get_auth_service, get_current_user, RequireRole
from app.auth.constants import Roles
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication & Users"])

@router.post("/login", response_model=ServiceResponse[Token])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service)
):
    """Authenticate and return a JWT."""
    return await service.login(form_data)

@router.get("/me", response_model=ServiceResponse[Any])
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current logged in user."""
    user = current_user.copy()
    user["id"] = str(user.pop("_id", ""))
    user.pop("password_hash", None)
    return ServiceResponse.ok("Current user retrieved.", data=user)

@router.post("/users", response_model=ServiceResponse[Any])
async def create_user(
    user: UserCreate,
    service: AuthService = Depends(get_auth_service),
    current_user: dict = Depends(RequireRole([Roles.SUPER_ADMIN]))
):
    """Create a new user (Admin only)."""
    return await service.create_user(user, current_user)
