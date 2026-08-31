import asyncio
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.api.dependencies.auth import get_auth_service
from app.auth.schemas import UserCreate, ApprovalAction
from fastapi.security import OAuth2PasswordRequestForm

async def test_module_11():
    print("--- Testing Auth & Workflow Engine ---")
    
    # 1. Test Password Hashing (Without DB)
    try:
        from app.auth.password import get_password_hash, verify_password
        pwd = "SecurePassword123!"
        hashed = get_password_hash(pwd)
        print(f"Original: {pwd}")
        print(f"Hashed: {hashed}")
        print(f"Verify Correct: {verify_password(pwd, hashed)}")
        print(f"Verify Wrong: {verify_password('wrong', hashed)}")
    except ImportError:
        print("Note: passlib/bcrypt not installed, skipping real hash test.")

    # 2. Test JWT Generation
    try:
        from app.auth.jwt import create_access_token, decode_access_token
        token = create_access_token({"sub": "admin", "role": "Super Admin"})
        print(f"\nGenerated JWT: {token[:30]}...")
        decoded = decode_access_token(token)
        print(f"Decoded payload: {decoded}")
    except ImportError:
        print("Note: pyjwt not installed, skipping real JWT test.")

    print("\n--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_module_11())
