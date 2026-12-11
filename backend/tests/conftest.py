import os
from datetime import datetime, timezone
from uuid import uuid4

os.environ.setdefault("CSRF_SIGNING_SECRET", "test-only-csrf-signing-secret-that-is-long-enough")

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth.dependencies import CurrentUser, require_roles
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.auth import Organization, Role, User, UserRole

test_router = APIRouter(prefix="/_test")


@test_router.get("/administrator-only")
def administrator_only(user: User = Depends(require_roles("administrator"))):
    return {"id": str(user.id)}


app.include_router(test_router)


@test_router.get("/identity")
def identity(user: CurrentUser):
    return {"id": str(user.id)}


@pytest.fixture
def db_engine():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as db:
        db.add(Organization(id=1, name="Test Organization", slug="default"))
        db.add_all(
            [
                Role(id=1, name="employee"),
                Role(id=2, name="finance_auditor"),
                Role(id=3, name="administrator"),
            ]
        )
        db.commit()
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db_factory(db_engine):
    return sessionmaker(bind=db_engine, expire_on_commit=False)


@pytest.fixture
def client(db_factory):
    def override_get_db():
        with db_factory() as db:
            try:
                yield db
                db.commit()
            except Exception:
                db.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def create_account(
    db_factory,
    *,
    email="active@example.com",
    status="active",
    role_name="employee",
    password="Example password 123!",
) -> User:
    with db_factory() as db:
        role = db.scalar(select(Role).where(Role.name == role_name))
        user = User(
            id=uuid4(),
            organization_id=1,
            full_name="Test User",
            email=email,
            password_hash=hash_password(password),
            status=status,
        )
        user.assigned_roles.append(UserRole(role=role))
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


def csrf_headers(client):
    response = client.get("/auth/csrf")
    assert response.status_code == 200
    return {"X-CSRF-Token": response.json()["csrf_token"]}

