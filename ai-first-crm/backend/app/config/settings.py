"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "AI First CRM"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me"
    api_prefix: str = "/api/v1"

    db_driver: str = "postgresql"
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "crm_user"
    db_password: str = "crm_password"
    db_name: str = "ai_first_crm"

    jwt_secret_key: str = "change-me-jwt"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    groq_api_key: str = ""
    groq_model: str = "gemma2-9b-it"
    groq_fallback_model: str = "llama-3.3-70b-versatile"

    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    rate_limit: str = "100/minute"

    @property
    def database_url(self) -> str:
        """Build SQLAlchemy database URL from settings."""
        if self.db_driver == "mysql":
            driver = "mysql+pymysql"
        elif self.db_driver.startswith("mysql"):
            driver = self.db_driver
        else:
            driver = "postgresql+psycopg2" if self.db_driver == "postgresql" else self.db_driver
        return (
            f"{driver}://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()


settings = get_settings()
