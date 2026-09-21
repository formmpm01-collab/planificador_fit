from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    database_url: str = "sqlite:///./fitlife.db"
    secret_key: str = "local-development-only-change-before-deployment"
    encryption_key: str = ""
    public_url: str = "http://localhost:8000"
    cookie_secure: bool = False
    openai_api_key: str = ""
    openai_model: str = ""
    ai_daily_requests: int = 30
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/google/callback"

    @model_validator(mode="after")
    def production(self):
        if self.app_env == "production":
            if len(self.secret_key) < 32 or self.secret_key.startswith(("local-", "replace-")):
                raise ValueError("Configure SECRET_KEY aleatoria en producción")
            if not self.cookie_secure or not self.public_url.startswith("https://"):
                raise ValueError("Producción requiere HTTPS y COOKIE_SECURE=true")
            if not self.database_url.startswith("postgresql"):
                raise ValueError("Producción requiere PostgreSQL")
            if not self.encryption_key:
                raise ValueError("Producción requiere ENCRYPTION_KEY")
        return self


@lru_cache
def get_settings():
    return Settings()
