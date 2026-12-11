import hashlib
import hmac
import secrets
import time

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.core.config import settings

password_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)
CSRF_MAX_AGE_SECONDS = 3600


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (InvalidHashError, VerificationError, VerifyMismatchError):
        return False


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_csrf_token(session_binding: str = "anonymous") -> str:
    timestamp = str(int(time.time()))
    nonce = secrets.token_urlsafe(24)
    payload = f"{timestamp}.{nonce}.{session_binding}"
    signature = hmac.new(settings.csrf_secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{timestamp}.{nonce}.{signature}"


def verify_csrf_token(token: str, session_binding: str = "anonymous") -> bool:
    try:
        timestamp, nonce, supplied_signature = token.split(".", maxsplit=2)
        issued_at = int(timestamp)
    except (AttributeError, ValueError):
        return False

    now = int(time.time())
    if issued_at > now or now - issued_at > CSRF_MAX_AGE_SECONDS:
        return False

    payload = f"{timestamp}.{nonce}.{session_binding}"
    expected_signature = hmac.new(
        settings.csrf_secret, payload.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(supplied_signature, expected_signature)

