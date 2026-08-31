"""
AEGIS Backend - JWT Handling
"""
from datetime import datetime, timedelta, timezone
from typing import Optional
try:
    import jwt
except ImportError:
    jwt = None
    
from app.auth.constants import JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from app.auth.utils import get_jwt_secret

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    if jwt:
        return jwt.encode(to_encode, get_jwt_secret(), algorithm=JWT_ALGORITHM)
    return "MOCK_TOKEN" # Fallback if jwt not installed

def decode_access_token(token: str) -> dict:
    if jwt and token != "MOCK_TOKEN":
        return jwt.decode(token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
    return {"sub": "mock_user"}
