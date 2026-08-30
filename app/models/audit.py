"""
AEGIS Backend - Audit Model
===========================

Stores audit records for important backend events.

Audit logs provide traceability for:
- Connector execution
- AI execution
- Database operations
- API requests
- Authentication events (future)
- Deployment events

This model is intentionally generic so future modules can reuse it.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field


class AuditModel(BaseModel):
    """
    Audit log document stored in MongoDB.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    event_id: str = Field(
        ...,
        description="Unique audit event identifier",
    )

    module: str = Field(
        ...,
        description="Originating backend module",
    )

    action: str = Field(
        ...,
        description="Operation performed",
    )

    status: str = Field(
        ...,
        description="SUCCESS | FAILED | WARNING",
    )

    message: str = Field(
        ...,
        description="Human readable event message",
    )

    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional structured information",
    )

    source: Optional[str] = Field(
        default=None,
        description="Connector/service responsible",
    )

    execution_time_ms: Optional[float] = Field(
        default=None,
        description="Execution time in milliseconds",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
    )


class AuditCreate(BaseModel):
    """
    Request model for creating an audit record.
    """

    event_id: str
    module: str
    action: str
    status: str
    message: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    source: Optional[str] = None
    execution_time_ms: Optional[float] = None


class AuditResponse(AuditModel):
    """
    API response model.
    """

    id: Optional[str] = None