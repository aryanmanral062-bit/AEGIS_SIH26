"""
AEGIS Backend - Auth Utils
"""
import os
def get_jwt_secret() -> str:
    return os.getenv("JWT_SECRET", "super-secret-fallback-key-for-sih-mvp-only")
