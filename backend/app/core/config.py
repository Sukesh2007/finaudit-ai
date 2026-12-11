from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    sqlserver_host: str = "127.0.0.1"
    sqlserver_port: int = 1433
    sqlserver_database: str = "FinAuditAI"
    sqlserver_username: str = ""
    sqlserver_password: SecretStr = SecretStr("")
    sqlserver_driver: str = "ODBC Driver 18 for SQL Server"
    sqlserver_trust_server_certificate: bool = True
    sqlserver_encrypt: bool = False

    session_cookie_name: str = "finaudit_session"
    session_cookie_path: str = "/"
    session_cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    session_cookie_secure: bool = False
    session_ttl_seconds: int = Field(default=28800, ge=300, le=604800)
    session_token_hash_algorithm: Literal["sha256"] = "sha256"

    csrf_cookie_name: str = "finaudit_csrf"
    csrf_header_name: str = "X-CSRF-Token"
    csrf_cookie_secure: bool = False
    csrf_cookie_samesite: Literal["lax", "strict", "none"] = "lax"
    csrf_signing_secret: SecretStr | None = None

    cors_allowed_origins: str = "http://localhost:5173"
    frontend_origin: str = "http://localhost:5173"
    cookie_domain: str | None = None

    @model_validator(mode="after")
    def validate_production_cookie_security(self) -> "Settings":
        if "*" in self.cors_origins:
            raise ValueError("Credentialed CORS requires explicit trusted origins.")
        if self.session_cookie_samesite == "none" and not self.session_cookie_secure:
            raise ValueError("SameSite=None requires a Secure session cookie.")
        if self.csrf_cookie_samesite == "none" and not self.csrf_cookie_secure:
            raise ValueError("SameSite=None requires a Secure CSRF cookie.")
        if self.app_env == "production":
            if not self.session_cookie_secure or not self.csrf_cookie_secure:
                raise ValueError("Production session and CSRF cookies must use Secure.")
            if not self.csrf_signing_secret or len(self.csrf_signing_secret.get_secret_value()) < 32:
                raise ValueError("Production requires a CSRF signing secret of at least 32 characters.")
        if self.cookie_domain == "":
            self.cookie_domain = None
        return self

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    @property
    def sqlalchemy_url(self) -> URL:
        return URL.create(
            "mssql+pyodbc",
            username=self.sqlserver_username,
            password=self.sqlserver_password.get_secret_value(),
            host=self.sqlserver_host,
            port=self.sqlserver_port,
            database=self.sqlserver_database,
            query={
                "driver": self.sqlserver_driver,
                "Encrypt": "yes" if self.sqlserver_encrypt else "no",
                "TrustServerCertificate": (
                    "yes" if self.sqlserver_trust_server_certificate else "no"
                ),
            },
        )

    @property
    def csrf_secret(self) -> bytes:
        if not self.csrf_signing_secret:
            raise RuntimeError(
                "CSRF_SIGNING_SECRET must be set in the environment before serving requests."
            )
        return self.csrf_signing_secret.get_secret_value().encode("utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

