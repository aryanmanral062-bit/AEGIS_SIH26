"""
API Dependencies Package
Exports all dependency injection callables for FastAPI Depends().
"""
from app.api.dependencies.imd import get_imd_service, set_imd_service
from app.database.mongodb import get_database

__all__ = ["get_database", "get_imd_service", "set_imd_service"]
