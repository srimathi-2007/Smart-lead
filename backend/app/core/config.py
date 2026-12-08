"""Application configuration loaded from environment variables."""

from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Centralized SmartLead AI backend settings."""

    APP_NAME: str = "SmartLead AI"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = f"sqlite:///{(PROJECT_ROOT / 'smartlead_local.db').as_posix()}"

    SECRET_KEY: str = "smartlead-dev-only-secret-key-change-in-production-env"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    RAW_DATASET_PATH: str = str(PROJECT_ROOT / "ml_engine" / "data" / "raw" / "Leads.csv")
    ML_ARTIFACTS_DIR: str = str(PROJECT_ROOT / "ml_engine" / "artifacts")
    ML_REPORTS_DIR: str = str(PROJECT_ROOT / "ml_engine" / "reports")

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
