"""
AEGIS Backend - Logging Configuration
Provides a structured, JSON-capable logger for the entire application.
Uses python-json-logger for machine-readable output in production and
a human-readable format for local development.
"""

import logging
import sys

from pythonjsonlogger import jsonlogger

from app.config.settings import get_settings


def configure_logging() -> None:
    """
    Configure the root logger once at application startup.
    Format is controlled by the LOG_FORMAT env variable:
      - "json"  -> structured JSON lines (ideal for log aggregators)
      - "text"  -> coloured, human-readable console output
    """
    settings = get_settings()

    log_level: int = getattr(logging, settings.log_level.upper(), logging.DEBUG)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove any existing handlers to avoid duplicate log lines.
    root_logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)

    if settings.log_format.lower() == "json":
        fmt = "%(asctime)s %(levelname)s %(name)s %(message)s"
        formatter = jsonlogger.JsonFormatter(fmt, datefmt="%Y-%m-%dT%H:%M:%S")
    else:
        fmt = "[%(asctime)s] %(levelname)-8s %(name)s - %(message)s"
        formatter = logging.Formatter(fmt, datefmt="%Y-%m-%d %H:%M:%S")

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

    # Quieten noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("motor").setLevel(logging.WARNING)
    logging.getLogger("pymongo").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.  Call this at module level in every file:
        logger = get_logger(__name__)
    """
    return logging.getLogger(name)
