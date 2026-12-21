from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    APP_NAME: str = "Swasthya Telangana"
    APP_ENV: str = "development"
    SECRET_KEY: str = "swasthya-telangana-dev-secret-key-change-in-prod-32chars"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    DATABASE_URL: str = (
        "postgresql+psycopg://swasthya_admin:swasthya_dev_password@localhost:5432/swasthya_telangana"
    )
    DATABASE_READONLY_URL: str = (
        "postgresql+psycopg://swasthya_reader:swasthya_reader_ro_pass@localhost:5432/swasthya_telangana"
    )

    # Zero-cost Google Gemini API (Google AI Studio free tier only)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    GEMINI_RPM_LIMIT: int = 12
    GEMINI_DAILY_LIMIT: int = 1000

    # Local embeddings via sentence-transformers (zero paid API calls)
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    EMBEDDING_DIMENSION: int = 384

    # Admin bootstrap account (used only if admin_users table is empty)
    ADMIN_DEFAULT_EMAIL: str = "admin@swasthyatelangana.local"
    ADMIN_DEFAULT_PASSWORD: str = "SwasthyaAdmin#2026"

    # Autonomous Refresh Scheduler
    DATA_REFRESH_ENABLED: bool = True
    DATA_REFRESH_INTERVAL_HOURS: int = 24
    REQUEST_RATE_LIMIT_SECONDS: float = 1.5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
