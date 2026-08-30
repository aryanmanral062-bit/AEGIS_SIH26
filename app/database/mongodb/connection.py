"""
AEGIS Backend - MongoDB Connection Manager
Manages the Motor async client lifecycle (connect / disconnect).
The client is stored as a module-level singleton so it can be
imported and used anywhere in the application.
"""

import logging

import motor.motor_asyncio
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from app.config.settings import get_settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level client & database references (populated at startup)
# ---------------------------------------------------------------------------
_client: motor.motor_asyncio.AsyncIOMotorClient | None = None
_database: motor.motor_asyncio.AsyncIOMotorDatabase | None = None


async def connect_to_mongodb() -> None:
    """
    Create the Motor client and verify connectivity.
    Called inside the FastAPI lifespan startup handler.
    """
    global _client, _database

    settings = get_settings()

    logger.info(
        "Connecting to MongoDB",
        extra={"uri": settings.mongodb_uri, "db": settings.mongodb_db_name},
    )

    _client = motor.motor_asyncio.AsyncIOMotorClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=5_000,   # fail fast in dev
        connectTimeoutMS=5_000,
        maxPoolSize=10,
    )

    # Ping to verify the connection is actually usable.
    try:
        await _client.admin.command("ping")
        _database = _client[settings.mongodb_db_name]
        logger.info(
            "MongoDB connected successfully",
            extra={"db": settings.mongodb_db_name},
        )
    except (ConnectionFailure, ServerSelectionTimeoutError) as exc:
        # SIH MVP: warn but do NOT crash — server starts in degraded mode.
        # /health will report "database": "disconnected" until MongoDB is up.
        logger.warning(
            "MongoDB unavailable at startup — running in DEGRADED mode. "
            "Start MongoDB and restart the server. Error: %s",
            exc,
        )
        _client = None


async def close_mongodb_connection() -> None:
    """
    Cleanly close the Motor client.
    Called inside the FastAPI lifespan shutdown handler.
    """
    global _client, _database

    if _client is not None:
        _client.close()
        _client = None
        _database = None
        logger.info("MongoDB connection closed")


def get_database() -> motor.motor_asyncio.AsyncIOMotorDatabase:
    """
    Return the active database instance.
    Raises RuntimeError if called before startup completes.
    """
    if _database is None:
        raise RuntimeError(
            "Database not initialised. "
            "Ensure connect_to_mongodb() has been awaited during startup."
        )
    return _database


def get_client() -> motor.motor_asyncio.AsyncIOMotorClient:
    """Return the raw Motor client (useful for health checks / admin ops)."""
    if _client is None:
        raise RuntimeError(
            "MongoDB client not initialised. "
            "Ensure connect_to_mongodb() has been awaited during startup."
        )
    return _client
