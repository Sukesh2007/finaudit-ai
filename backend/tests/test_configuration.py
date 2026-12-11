from pydantic import SecretStr
import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_sqlserver_url_safely_encodes_at_and_hash_in_password():
    settings = Settings(
        _env_file=None,
        sqlserver_host="localhost",
        sqlserver_username="test_user",
        sqlserver_password=SecretStr("sample@password#value"),
        sqlserver_database="FinAuditAI",
    )

    url = settings.sqlalchemy_url.render_as_string(hide_password=False)

    assert "sample%40password%23value" in url
    assert "sample@password#value" not in url


def test_credentialed_cors_rejects_wildcard_origins():
    with pytest.raises(ValidationError, match="explicit trusted origins"):
        Settings(_env_file=None, cors_allowed_origins="*")


def test_production_requires_secure_session_and_csrf_cookies():
    with pytest.raises(ValidationError, match="must use Secure"):
        Settings(
            _env_file=None,
            app_env="production",
            csrf_signing_secret=SecretStr("x" * 48),
        )


