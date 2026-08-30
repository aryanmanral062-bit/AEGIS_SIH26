"""
Mock Data Package
Provides synthetic data providers for all agency connectors.
Used for development and SIH demo when live APIs are unavailable.

WARNING: All data in this package is SYNTHETIC. 
         It MUST NOT be used for real operational decisions.
"""
from app.connectors.mock import imd_mock

__all__ = ["imd_mock"]
