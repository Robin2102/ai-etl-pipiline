"""
Application settings — think Django settings.py, but typed and env-driven.

Pydantic Settings loads from environment variables automatically.
Example: APP_DEBUG=true in .env → settings.debug is True
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI ETL Pipeline"
    debug: bool = False
    api_prefix: str = "/api/v1"

    # Step 3+ — used once SQLAlchemy / file storage are wired up
    database_url: str = "postgresql://etl:etl@localhost:5432/ai_etl"
    redis_url: str = "redis://localhost:6379/0"
    storage_path: str = "storage"


settings = Settings()
