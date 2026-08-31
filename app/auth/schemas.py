"""
AEGIS Backend - Auth Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, timezone
import uuid

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    username: str
    password: str
    role: str
    department: str
    state: Optional[str] = None
    district: Optional[str] = None

class UserRead(BaseModel):
    id: str = Field(alias="_id")
    full_name: str
    email: str
    username: str
    role: str
    department: str
    active: bool
    created_at: datetime

class ApprovalAction(BaseModel):
    decision: str # Approved, Rejected, Cancelled
    comments: str

class AuditLogCreate(BaseModel):
    action: str
    user_id: str
    username: str
    details: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(tz=timezone.utc))
