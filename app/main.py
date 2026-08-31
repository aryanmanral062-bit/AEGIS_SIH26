"""
AEGIS Backend - Application Entry Point
========================================
Smart India Hackathon MVP Prototype
Module 1 + Module 2

This module:
  - Configures structured logging
  - Wires up FastAPI with metadata, CORS, and routers
  - Manages MongoDB connection via the lifespan context manager
  - Manages IMDService lifecycle (Module 2)
  - Exposes GET /health (Module 1) and IMD connector endpoints (Module 2)
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.database.mongodb import close_mongodb_connection, connect_to_mongodb
from app.utils.logger import configure_logging, get_logger
from app.services.imd_service import IMDService
from app.api.dependencies.imd import set_imd_service

# ---------------------------------------------------------------------------
# Logging must be configured before anything else imports the logger.
# ---------------------------------------------------------------------------
configure_logging()
logger = get_logger(__name__)

settings = get_settings()


# ---------------------------------------------------------------------------
# Lifespan - startup & shutdown events (FastAPI 0.95+ recommended pattern)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Manage the application lifecycle:
      - startup  : establish MongoDB connection
      - shutdown : cleanly close MongoDB connection
    """
    # â”€â”€ Startup â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    logger.info(
        "Starting %s v%s [env=%s]",
        settings.app_name,
        settings.app_version,
        settings.app_env,
    )
    await connect_to_mongodb()

    # Module 2: initialise IMD service and register it for dependency injection
    imd_service = IMDService()
    await imd_service.startup()
    set_imd_service(imd_service)

    logger.info("%s is ready to accept requests", settings.app_name)

    yield  # Application runs here

    # â”€â”€ Shutdown â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    logger.info("Shutting down %s ...", settings.app_name)
    await imd_service.shutdown()
    await close_mongodb_connection()
    logger.info("Shutdown complete")


# ---------------------------------------------------------------------------
# FastAPI application factory
# ---------------------------------------------------------------------------
def create_application() -> FastAPI:
    """
    Construct and configure the FastAPI application instance.
    Keeping this in a factory function makes it easy to reuse in tests.
    """
    application = FastAPI(
        title=settings.app_name,
        description=(
            "AEGIS - AI-powered Geospatial Disaster Intelligence System. "
            "Smart India Hackathon MVP Backend."
        ),
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # â”€â”€ CORS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # â”€â”€ Routers â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    from app.api.router import root_router
    application.include_router(root_router)

    logger.debug("Application factory complete - routes registered")
    return application


# ---------------------------------------------------------------------------
# Application instance (imported by Uvicorn)
# ---------------------------------------------------------------------------
app: FastAPI = create_application()
