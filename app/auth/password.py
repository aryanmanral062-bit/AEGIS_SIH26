"""
AEGIS Backend - Password Hashing
"""
try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except ImportError:
    pwd_context = None

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not pwd_context: return plain_password == hashed_password
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    if not pwd_context: return password
    return pwd_context.hash(password)
