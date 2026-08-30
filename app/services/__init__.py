"""
AEGIS Services Package
Exports service classes for use via FastAPI dependency injection.
"""
from app.services.imd_service import IMDService

__all__ = ["IMDService"]
