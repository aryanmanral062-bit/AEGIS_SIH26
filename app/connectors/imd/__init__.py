"""
IMD Connector Package
Re-exports the main connector class for clean imports.
"""
from app.connectors.imd.connector import IMDConnector
from app.connectors.imd.config import get_imd_settings, IMDSettings

__all__ = ["IMDConnector", "get_imd_settings", "IMDSettings"]
