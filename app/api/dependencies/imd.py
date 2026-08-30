"""
AEGIS Backend - IMD Dependency Injection
==========================================
Provides the shared IMDService instance to route handlers via
FastAPI Depends().

The service instance is stored at module level so it is shared
across all requests (singleton-per-process). It is initialised
during app startup and cleaned up during shutdown.
"""

import logging
from typing import Optional

from app.services.imd_service import IMDService

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level singleton (populated by lifespan events in main.py)
# ---------------------------------------------------------------------------
_imd_service: Optional[IMDService] = None


def set_imd_service(service: IMDService) -> None:
    """Called once at startup to register the service instance."""
    global _imd_service
    _imd_service = service
    logger.debug("IMDService registered in dependency module")


async def get_imd_service() -> IMDService:
    """
    FastAPI dependency that returns the shared IMDService.
    Raises RuntimeError if called before startup completes.
    """
    if _imd_service is None:
        raise RuntimeError(
            "IMDService not initialised. "
            "Ensure app startup lifespan completed successfully."
        )
    return _imd_service
