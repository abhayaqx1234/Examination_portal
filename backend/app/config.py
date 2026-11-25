import os
import logging
from pathlib import Path
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SQLITE_PATH = (BASE_DIR / "minor.db").as_posix()


class Settings(BaseSettings):
    PROJECT_NAME: str = "Online Examination Portal"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"  # 'development', 'production', 'testing'
    API_V1_PREFIX: str = "/api/v1"
    
    # Database Settings (PostgreSQL primary, SQLite fallback)
    DATABASE_URL: Optional[str] = None
    SQLITE_URL: str = f"sqlite:///{DEFAULT_SQLITE_PATH}"

    # Security & JWT
    SECRET_KEY: str = "online-examination-portal-jwt-secret-key-production-change-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 180

    # CORS
    ALLOWED_ORIGINS: str = "*"

    @property
    def cors_origins(self) -> List[str]:
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()

if settings.ENVIRONMENT == "production" or (settings.DATABASE_URL and "online-examination-portal-jwt-secret-key" in settings.SECRET_KEY):
    logger.warning(
        "SECURITY WARNING: You are running with the default SECRET_KEY in what appears to be a production environment. Set a unique SECRET_KEY in your environment variables!"
    )
