"""
AEGIS Backend - System Status Model
===================================

Represents the health and runtime status of the AEGIS backend.

This model is used by:
- Health API
- Deployment monitoring
- Render/Railway health checks
- Future Admin Dashboard
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict, Field


class ConnectorStatus(BaseModel):
    """
    Status of an individual connector.
    """

    name: str

    status: str

    last_checked: Optional[datetime] = None

    message: Optional[str] = None


class SystemStatusModel(BaseModel):
    """
    Overall backend system status.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    service_name: str = "AEGIS Backend"

    version: str = "1.0.0"

    environment: str

    deployment_target: str

    api_status: str = "healthy"

    database_connected: bool = False

    uptime_seconds: float = 0.0

    connectors: Dict[str, ConnectorStatus] = Field(
        default_factory=dict,
        description="Status of all registered connectors",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
    )


class SystemStatusResponse(SystemStatusModel):
    """
    API response model.
    """

    id: Optional[str] = None