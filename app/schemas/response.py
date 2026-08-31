"""
AEGIS Backend - Standard Service Response
=========================================
Ensures a consistent response format across all services.
"""
from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel, Field
from datetime import datetime, timezone

T = TypeVar("T")

class ServiceResponse(BaseModel, Generic[T]):
    """Standardized response from the Service Layer."""
    success: bool
    message: str
    data: Optional[T] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))

    @classmethod
    def ok(cls, message: str = "Success", data: Optional[T] = None) -> "ServiceResponse[T]":
        return cls(success=True, message=message, data=data)

    @classmethod
    def fail(cls, message: str = "Failure", data: Optional[T] = None) -> "ServiceResponse[T]":
        return cls(success=False, message=message, data=data)
