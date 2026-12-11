from collections.abc import Callable
from hashlib import sha256
import hmac


from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.auth.router import router as auth_router
from app.core.config import settings

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

app = FastAPI(title="FinAudit AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", settings.csrf_header_name, "X-Request-ID"],
)


@app.middleware("http")
async def csrf_protection(request: Request, call_next: Callable):
    if request.method.upper() not in SAFE_METHODS:
        cookie_token = request.cookies.get(settings.csrf_cookie_name)
        header_token = request.headers.get(settings.csrf_header_name)
        session_cookie = request.cookies.get(settings.session_cookie_name)
        binding = sha256(session_cookie.encode("utf-8")).hexdigest() if session_cookie else "anonymous"
        if (
            not cookie_token
            or not header_token
            or not hmac.compare_digest(cookie_token, header_token)
            or not _is_valid_csrf_signature(cookie_token, binding)
        ):
            return JSONResponse(
                status_code=403,
                content={"detail": "CSRF token is missing or invalid."},
            )
    return await call_next(request)


def _is_valid_csrf_signature(token: str, binding: str) -> bool:
    from app.core.security import verify_csrf_token

    return verify_csrf_token(token, binding)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        {"field": ".".join(str(part) for part in error["loc"][1:]), "message": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "detail": {
                "code": "validation_error",
                "message": "Request validation failed.",
                "fields": errors,
            }
        },
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router)

