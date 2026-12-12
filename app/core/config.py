from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse
from cryptography.fernet import Fernet
from pydantic import model_validator, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    app_env: Literal["development", "desktop", "production"] = "development"
    database_url: str = "sqlite:///./fitlife.db"
    secret_key: str = "local-development-only-change-before-deployment"
    encryption_key: str = ""
    public_url: str = "http://localhost:8000"
    cookie_secure: bool = False
    log_directory: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    external_weather_enabled: bool = True
    groq_api_key: SecretStr = SecretStr('')
    groq_free_plan_confirmed: bool = False

    @model_validator(mode="after")
    def production(self):
        if self.app_env == "desktop":
            origin = urlparse(self.public_url)
            if (
                not self.database_url.startswith("sqlite:///")
                or origin.scheme != "http"
                or origin.hostname != "127.0.0.1"
                or origin.port is None
                or origin.username is not None
                or origin.path not in ("", "/")
            ):
                raise ValueError("Escritorio requiere SQLite y una URL local 127.0.0.1")
            if len(self.secret_key) < 32 or self.secret_key.startswith(("local-", "replace-")):
                raise ValueError("Escritorio requiere SECRET_KEY aleatoria")
            try:
                Fernet(self.encryption_key.encode())
            except (ValueError, TypeError):
                raise ValueError("Escritorio requiere ENCRYPTION_KEY válida") from None
        if self.app_env == "production":
            if len(self.secret_key) < 32 or self.secret_key.startswith(("local-", "replace-")):
                raise ValueError("Configure SECRET_KEY aleatoria en producción")
            origin = urlparse(self.public_url)
            if (not self.cookie_secure or origin.scheme != "https" or not origin.hostname
                    or origin.username is not None or origin.password is not None
                    or origin.path not in ("", "/") or origin.query or origin.fragment):
                raise ValueError("Producción requiere HTTPS y COOKIE_SECURE=true")
            if not self.database_url.startswith("postgresql"):
                raise ValueError("Producción requiere PostgreSQL")
            try:
                Fernet(self.encryption_key.encode())
            except (ValueError, TypeError):
                raise ValueError("Producción requiere ENCRYPTION_KEY válida") from None
        return self

    def origin_is_allowed(self, origin: str | None) -> bool:
        """Accept the configured origin, plus loopback aliases during local development."""
        if not origin:
            return True
        configured = self.public_url.rstrip("/")
        if origin.rstrip("/") == configured:
            return True
        if self.app_env != "development":
            return False
        parsed = urlparse(origin)
        expected = urlparse(configured)
        return (
            parsed.scheme == expected.scheme
            and parsed.port == expected.port
            and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
            and expected.hostname in {"localhost", "127.0.0.1", "::1"}
        )


@lru_cache
def get_settings():
    return Settings()
