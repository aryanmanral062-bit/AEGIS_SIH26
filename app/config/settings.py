"""
AEGIS Backend - Application Settings
Loads and validates all environment variables using Pydantic Settings.

All env vars are prefixed with AEGIS_ to avoid collisions with
system-level environment variables (e.g. DEBUG, HOST, PORT).
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration for the AEGIS backend.
    All values are sourced from environment variables / .env file.
    Prefix: AEGIS_
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="AEGIS_",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────────
    app_name: str = "AEGIS Backend"
    app_version: str = "1.0.0"
    app_env: str = "development"
    debug: bool = True

    # ── Server ───────────────────────────────────────────────────────────────
    host: str = "127.0.0.1"
    port: int = 8000

    # ── MongoDB ──────────────────────────────────────────────────────────────
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "aegis_db"

    # ── CORS ─────────────────────────────────────────────────────────────────
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"

    # ── Logging ──────────────────────────────────────────────────────────────
    log_level: str = "DEBUG"
    log_format: str = "json"

    @property
    def cors_origins(self) -> List[str]:
        """Return CORS allowed origins as a Python list."""
        return [origin.strip() for origin in self.allowed_origins.split(",")]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Return a cached singleton Settings instance.
    Use dependency injection via FastAPI Depends() in route handlers.
    """
    return Settings()
