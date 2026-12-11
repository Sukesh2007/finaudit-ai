from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.auth.dependencies import CurrentUser, DbSession
from app.core.config import settings
from app.core.security import (
    create_csrf_token,
    hash_password,
    hash_session_token,
    new_session_token,
    verify_password,
)
from app.models.auth import Organization, Role, User, UserRole, UserSession
from app.schemas.auth import (
    AuthenticatedUser,
    CsrfResponse,
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
)

router = APIRouter(prefix="/auth", tags=["authentication"])


def _user_response(user: User) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        status=user.status,
        roles=sorted(item.role.name for item in user.assigned_roles),
        created_at=user.created_at,
    )


def _set_cookie(
    response: Response,
    *,
    name: str,
    value: str,
    httponly: bool,
    max_age: int,
    path: str,
    samesite: str,
    secure: bool,
) -> None:
    response.set_cookie(
        key=name,
        value=value,
        max_age=max_age,
        path=path,
        domain=settings.cookie_domain,
        secure=secure,
        httponly=httponly,
        samesite=samesite,
    )


def _role_loaded_user(db: Session, user_id: object) -> User:
    user = db.execute(
        select(User)
        .options(joinedload(User.assigned_roles).joinedload(UserRole.role))
        .where(User.id == user_id)
    ).unique().scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    return user


@router.get("/csrf", response_model=CsrfResponse)
def csrf_token(request: Request, response: Response) -> CsrfResponse:
    current_session_token = request.cookies.get(settings.session_cookie_name)
    binding = hash_session_token(current_session_token) if current_session_token else "anonymous"
    token = create_csrf_token(binding)
    _set_cookie(
        response,
        name=settings.csrf_cookie_name,
        value=token,
        httponly=False,
        max_age=3600,
        path="/",
        samesite=settings.csrf_cookie_samesite,
        secure=settings.csrf_cookie_secure,
    )
    return CsrfResponse(csrf_token=token)


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: DbSession) -> RegisterResponse:
    normalized_email = str(payload.email).strip().lower()
    organization = db.scalar(select(Organization).where(Organization.slug == "default"))
    employee_role = db.scalar(select(Role).where(Role.name == "employee"))
    if organization is None or employee_role is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Account registration is temporarily unavailable.",
        )

    user = User(
        organization_id=organization.id,
        full_name=payload.full_name,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        status="pending",
    )
    user.assigned_roles.append(UserRole(role=employee_role))
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email is already registered.",
        ) from exc

    return RegisterResponse(
        user=_user_response(user),
        message="Registration received. Your account is pending approval.",
    )


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: DbSession,
) -> LoginResponse:
    normalized_email = str(payload.email).strip().lower()
    organization = db.scalar(select(Organization).where(Organization.slug == "default"))
    user = None
    if organization is not None:
        user = db.execute(
            select(User)
            .options(joinedload(User.assigned_roles).joinedload(UserRole.role))
            .where(User.organization_id == organization.id, User.email == normalized_email)
        ).unique().scalar_one_or_none()

    if user is None or not verify_password(user.password_hash, payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email or password is incorrect.")
    if user.status == "pending":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is pending approval.",
        )
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is disabled.",
        )

    raw_token = new_session_token()
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=settings.session_ttl_seconds)
    user_session = UserSession(
        user_id=user.id,
        token_hash=hash_session_token(raw_token),
        created_at=now,
        expires_at=expires_at,
        revoked=False,
        last_activity_at=now,
    )
    db.add(user_session)
    db.flush()

    _set_cookie(
        response,
        name=settings.session_cookie_name,
        value=raw_token,
        httponly=True,
        max_age=settings.session_ttl_seconds,
        path=settings.session_cookie_path,
        samesite=settings.session_cookie_samesite,
        secure=settings.session_cookie_secure,
    )
    csrf = create_csrf_token(user_session.token_hash)
    _set_cookie(
        response,
        name=settings.csrf_cookie_name,
        value=csrf,
        httponly=False,
        max_age=min(settings.session_ttl_seconds, 3600),
        path="/",
        samesite=settings.csrf_cookie_samesite,
        secure=settings.csrf_cookie_secure,
    )
    return LoginResponse(user=_user_response(user), csrf_token=csrf)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, db: DbSession) -> Response:
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        token_hash = hash_session_token(token)
        user_session = db.scalar(
            select(UserSession).where(UserSession.token_hash == token_hash)
        )
        if user_session is not None and not user_session.revoked:
            user_session.revoked = True

    response.delete_cookie(
        key=settings.session_cookie_name,
        path=settings.session_cookie_path,
        domain=settings.cookie_domain,
        secure=settings.session_cookie_secure,
        httponly=True,
        samesite=settings.session_cookie_samesite,
    )
    response.delete_cookie(
        key=settings.csrf_cookie_name,
        path="/",
        domain=settings.cookie_domain,
        secure=settings.csrf_cookie_secure,
        httponly=False,
        samesite=settings.csrf_cookie_samesite,
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/me", response_model=AuthenticatedUser)
def current_user(user: CurrentUser) -> AuthenticatedUser:
    return _user_response(user)

