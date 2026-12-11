from collections.abc import Callable
from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.db.session import get_db
from app.models.auth import User, UserRole, UserSession
from app.core.security import hash_session_token

DbSession = Annotated[Session, Depends(get_db)]


def _utc_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def get_current_user(request: Request, db: DbSession) -> User:
    token = request.cookies.get(settings.session_cookie_name)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")

    now = datetime.now(timezone.utc)
    token_hash = hash_session_token(token)
    db_session = db.execute(
        select(UserSession)
        .options(
            joinedload(UserSession.user)
            .joinedload(User.assigned_roles)
            .joinedload(UserRole.role)
        )
        .where(UserSession.token_hash == token_hash)
    ).unique().scalar_one_or_none()
    if (
        db_session is None
        or db_session.revoked
        or _utc_datetime(db_session.expires_at) <= now
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session is invalid or expired.")

    user = db_session.user
    if user.status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not active.")

    db_session.last_activity_at = now
    request.state.session_binding = token_hash
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*allowed_roles: str) -> Callable:
    def role_dependency(user: CurrentUser) -> User:
        user_roles = {assigned.role.name for assigned in user.assigned_roles}
        if not user_roles.intersection(allowed_roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions.")
        return user

    return role_dependency


def require_self_or_administrator(user: User, target_user_id: UUID) -> None:
    if user.id == target_user_id:
        return
    if not any(item.role.name == "administrator" for item in user.assigned_roles):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions.")

