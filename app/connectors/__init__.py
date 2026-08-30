"""
AEGIS Connectors Package
Re-exports the BaseConnector and common types for easy imports.
"""
from app.connectors.base import (
    BaseConnector,
    ConnectorInfo,
    ConnectorHealthReport,
    ConnectorStatus,
)

__all__ = [
    "BaseConnector",
    "ConnectorInfo",
    "ConnectorHealthReport",
    "ConnectorStatus",
]
