"""
AEGIS Backend - Database API Routes
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.schemas.response import ServiceResponse
from app.api.dependencies.database import get_database_dependency

router = APIRouter(prefix="/database", tags=["Database"])

@router.get("/status", response_model=ServiceResponse[Any])
async def get_database_status(
    db: AsyncIOMotorDatabase = Depends(get_database_dependency)
):
    """Check MongoDB connection status."""
    try:
        await db.command("ping")
        return ServiceResponse.ok("Database is connected and healthy.", data={"status": "connected"})
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database unavailable: {str(e)}")

@router.get("/collections", response_model=ServiceResponse[List[str]])
async def get_database_collections(
    db: AsyncIOMotorDatabase = Depends(get_database_dependency)
):
    """Retrieve all available MongoDB collections."""
    try:
        collections = await db.list_collection_names()
        return ServiceResponse.ok("Collections retrieved successfully.", data=collections)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
