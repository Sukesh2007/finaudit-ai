from sqlalchemy import false, select, update
from sqlalchemy.orm import Session

from app.models.auth import Role, User, UserRole, UserSession


def replace_user_roles(db: Session, user: User, role_names: set[str]) -> None:
    roles = list(db.scalars(select(Role).where(Role.name.in_(role_names))))
    if {role.name for role in roles} != role_names:
        raise ValueError("One or more requested roles do not exist.")

    user.assigned_roles.clear()
    user.assigned_roles.extend(UserRole(role=role) for role in roles)
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == user.id, UserSession.revoked == false())
        .values(revoked=True)
    )

