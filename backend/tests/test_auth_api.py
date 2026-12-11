from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.core.security import hash_session_token, verify_password
from app.models.auth import Role, User, UserRole, UserSession
from tests.conftest import create_account, csrf_headers


def register_payload(**overrides):
    payload = {
        "full_name": "Avery Employee",
        "email": "avery@example.com",
        "password": "Secure example password 123!",
    }
    payload.update(overrides)
    return payload


def test_registration_creates_pending_employee_with_argon2id_hash(client, db_factory):
    response = client.post(
        "/auth/register",
        json=register_payload(),
        headers=csrf_headers(client),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user"]["status"] == "pending"
    assert body["user"]["roles"] == ["employee"]
    assert body["user"]["email"] == "avery@example.com"
    assert "pending approval" in body["message"].lower()

    with db_factory() as db:
        user = db.scalar(select(User).where(User.email == "avery@example.com"))
        assert user is not None
        assert user.password_hash.startswith("$argon2id$")
        assert verify_password(user.password_hash, "Secure example password 123!")
        assert not verify_password(user.password_hash, "wrong password")
        roles = list(db.scalars(select(UserRole).where(UserRole.user_id == user.id)))
        assert [item.role.name for item in roles] == ["employee"]


def test_registration_does_not_accept_or_assign_submitted_role(client, db_factory):
    response = client.post(
        "/auth/register",
        json=register_payload(role="administrator"),
        headers=csrf_headers(client),
    )

    assert response.status_code == 201
    assert response.json()["user"]["roles"] == ["employee"]


def test_duplicate_registration_is_rejected(client):
    payload = register_payload()
    first = client.post("/auth/register", json=payload, headers=csrf_headers(client))
    duplicate = client.post("/auth/register", json=payload, headers=csrf_headers(client))

    assert first.status_code == 201
    assert duplicate.status_code == 409
    assert "password_hash" not in duplicate.text


def test_registration_validates_password_length_and_email(client):
    too_short = client.post(
        "/auth/register",
        json=register_payload(password="short"),
        headers=csrf_headers(client),
    )
    invalid_email = client.post(
        "/auth/register",
        json=register_payload(email="not-an-email"),
        headers=csrf_headers(client),
    )

    assert too_short.status_code == 422
    assert invalid_email.status_code == 422
    assert '"short"' not in too_short.text


def test_pending_user_cannot_login_or_receive_session(client, db_factory):
    response = client.post(
        "/auth/register",
        json=register_payload(),
        headers=csrf_headers(client),
    )
    assert response.status_code == 201

    login = client.post(
        "/auth/login",
        json={"email": "avery@example.com", "password": "Secure example password 123!"},
        headers=csrf_headers(client),
    )

    assert login.status_code == 403
    assert "pending approval" in login.json()["detail"].lower()
    assert client.cookies.get("finaudit_session") is None
    with db_factory() as db:
        assert db.scalar(select(UserSession)) is None


def test_login_sets_http_only_cookie_and_only_persists_token_hash(client, db_factory):
    create_account(db_factory)
    response = client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )

    assert response.status_code == 200
    raw_token = client.cookies.get("finaudit_session")
    assert raw_token
    assert raw_token not in response.text
    cookie_header = response.headers["set-cookie"].lower()
    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header

    with db_factory() as db:
        session_record = db.scalar(select(UserSession))
        assert session_record is not None
        assert session_record.token_hash == hash_session_token(raw_token)
        assert raw_token != session_record.token_hash


def test_invalid_password_does_not_create_session(client, db_factory):
    create_account(db_factory)
    response = client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "wrong password"},
        headers=csrf_headers(client),
    )

    assert response.status_code == 401
    with db_factory() as db:
        assert db.scalar(select(UserSession)) is None


def test_current_user_requires_valid_session_and_returns_safe_roles(client, db_factory):
    create_account(db_factory, role_name="finance_auditor")
    login = client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )
    assert login.status_code == 200
    response = client.get("/auth/me")

    assert response.status_code == 200
    body = response.json()
    assert body["roles"] == ["finance_auditor"]
    assert body["status"] == "active"
    assert "password_hash" not in body
    assert "token" not in body


def test_missing_invalid_expired_and_revoked_sessions_are_rejected(client, db_factory):
    assert client.get("/auth/me").status_code == 401

    client.cookies.set("finaudit_session", "invalid-session-token")
    assert client.get("/auth/me").status_code == 401
    client.cookies.clear()

    create_account(db_factory)
    client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )
    raw_token = client.cookies.get("finaudit_session")
    with db_factory() as db:
        session_record = db.scalar(
            select(UserSession).where(UserSession.token_hash == hash_session_token(raw_token))
        )
        session_record.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()
    assert client.get("/auth/me").status_code == 401

    client.cookies.clear()
    client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )
    raw_token = client.cookies.get("finaudit_session")
    with db_factory() as db:
        session_record = db.scalar(
            select(UserSession).where(UserSession.token_hash == hash_session_token(raw_token))
        )
        session_record.revoked = True
        db.commit()
    assert client.get("/auth/me").status_code == 401


def test_logout_revokes_session_and_clears_cookies(client, db_factory):
    create_account(db_factory)
    client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )
    raw_token = client.cookies.get("finaudit_session")
    response = client.post("/auth/logout", headers=csrf_headers(client))

    assert response.status_code == 204
    with db_factory() as db:
        session_record = db.scalar(
            select(UserSession).where(UserSession.token_hash == hash_session_token(raw_token))
        )
        assert session_record.revoked is True
    assert client.get("/auth/me").status_code == 401


def test_state_changing_requests_require_valid_csrf_token(client):
    response = client.post("/auth/register", json=register_payload())
    assert response.status_code == 403

    headers = csrf_headers(client)
    headers["X-CSRF-Token"] = "tampered"
    response = client.post("/auth/register", json=register_payload(), headers=headers)
    assert response.status_code == 403


def test_backend_role_authorization_denies_employee_admin_route(client, db_factory):
    create_account(db_factory, role_name="employee")
    client.post(
        "/auth/login",
        json={"email": "active@example.com", "password": "Example password 123!"},
        headers=csrf_headers(client),
    )

    response = client.get("/_test/administrator-only")
    assert response.status_code == 403


def test_role_change_revokes_existing_sessions(db_factory):
    from app.auth.service import replace_user_roles

    user = create_account(db_factory, role_name="employee")
    with db_factory() as db:
        db_user = db.get(User, user.id)
        session_record = UserSession(
            user_id=user.id,
            token_hash="a" * 64,
            created_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            revoked=False,
            last_activity_at=datetime.now(timezone.utc),
        )
        db.add(session_record)
        db.flush()
        replace_user_roles(db, db_user, {"administrator"})
        db.commit()
        assert session_record.revoked is True
        assert [item.role.name for item in db_user.assigned_roles] == ["administrator"]


def test_employee_resource_scope_allows_self_and_denies_another_user(db_factory):
    from app.auth.dependencies import require_self_or_administrator

    employee = create_account(db_factory, role_name="employee")
    with db_factory() as db:
        db_employee = db.get(User, employee.id)
        require_self_or_administrator(db_employee, employee.id)
        with pytest.raises(HTTPException) as error:
            require_self_or_administrator(db_employee, uuid4())
        assert error.value.status_code == 403

