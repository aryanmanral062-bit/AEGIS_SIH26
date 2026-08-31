"""
AEGIS Backend - Auth & Workflow Service
"""
import logging
from typing import Any, List, Dict
from datetime import datetime, timezone
import uuid
from app.database.repositories.auth_repositories import UserRepository, AuditRepository
from app.database.repositories.relocation_repository import RelocationRepository
from app.auth.schemas import UserCreate, UserRead, Token, ApprovalAction, AuditLogCreate
from app.auth.security import get_password_hash, verify_password, create_access_token
from app.schemas.response import ServiceResponse
from fastapi.security import OAuth2PasswordRequestForm

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self, user_repo: UserRepository, audit_repo: AuditRepository, plan_repo: RelocationRepository):
        self._user_repo = user_repo
        self._audit_repo = audit_repo
        self._plan_repo = plan_repo

    async def log_audit(self, action: str, user_id: str, username: str, details: str):
        log = AuditLogCreate(action=action, user_id=user_id, username=username, details=details)
        await self._audit_repo.insert_one(log.model_dump())

    async def create_user(self, user: UserCreate, actor: dict) -> ServiceResponse[Any]:
        existing = await self._user_repo.find_by_username(user.username)
        if existing:
            return ServiceResponse.error("Username already exists.")
            
        user_dict = user.model_dump()
        user_dict["password_hash"] = get_password_hash(user_dict.pop("password"))
        user_dict["active"] = True
        user_dict["_id"] = str(uuid.uuid4())
        user_dict["created_at"] = datetime.now(timezone.utc)
        
        await self._user_repo.insert_one(user_dict)
        await self.log_audit("USER_CREATED", actor.get("_id", "sys"), actor.get("username", "sys"), f"Created user {user.username}")
        
        user_dict["id"] = user_dict.pop("_id")
        del user_dict["password_hash"]
        return ServiceResponse.ok("User created.", data=user_dict)

    async def login(self, form_data: OAuth2PasswordRequestForm) -> ServiceResponse[Token]:
        user = await self._user_repo.find_by_username(form_data.username)
        if not user or not verify_password(form_data.password, user["password_hash"]):
            await self.log_audit("LOGIN_FAILED", "unknown", form_data.username, "Invalid credentials")
            return ServiceResponse.error("Incorrect username or password.")
            
        if not user.get("active", True):
            return ServiceResponse.error("Account is inactive.")
            
        access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
        await self.log_audit("LOGIN_SUCCESS", str(user["_id"]), user["username"], "User logged in")
        return ServiceResponse.ok("Login successful.", data=Token(access_token=access_token))

    async def approve_plan(self, plan_id: str, action: ApprovalAction, actor: dict) -> ServiceResponse[Any]:
        plan = await self._plan_repo.find_by_id(plan_id)
        if not plan:
            return ServiceResponse.error("Plan not found.")
            
        # Update plan status
        await self._plan_repo.collection.update_one(
            {"_id": plan_id},
            {"$set": {
                "approval_status": action.decision,
                "approved_by": actor.get("username"),
                "approval_comments": action.comments,
                "approval_timestamp": datetime.now(timezone.utc)
            }}
        )
        
        await self.log_audit("PLAN_REVIEWED", str(actor.get("_id")), actor.get("username"), f"{action.decision} plan {plan_id}")
        return ServiceResponse.ok(f"Plan {action.decision.lower()} successfully.")

    async def get_audit_logs(self) -> ServiceResponse[List[Any]]:
        logs = await self._audit_repo.get_recent_logs()
        for log in logs: log["_id"] = str(log["_id"])
        return ServiceResponse.ok("Audit logs retrieved.", data=logs)
