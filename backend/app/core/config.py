"""
Application settings — think Django settings.py, but typed and env-driven.

Pydantic Settings loads from environment variables automatically.
Example: APP_DEBUG=true in .env → settings.debug is True
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI ETL Pipeline"
    debug: bool = False
    api_prefix: str = "/api/v1"

    # Host port 5433 maps to container 5432 (avoids local Postgres on 5432)
    database_url: str = "postgresql://etl:etl@localhost:5433/ai_etl"
    redis_url: str = "redis://localhost:6379/0"
    storage_path: str = "storage"

    @property
    def storage_root(self) -> Path:
        path = Path(self.storage_path)
        if not path.is_absolute():
            path = _BACKEND_DIR / path
        return path


settings = Settings()
