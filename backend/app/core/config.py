"""Settings loaded from environment variables (pydantic-settings)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo-root .env (backend/app/core/config.py -> parents[3]). Real env vars win over the file.
ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_ENV_FILE, extra="ignore")

    app_env: Literal["local", "test", "staging", "prod"] = "local"
    app_version: str = "0.1.0-dev"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # Runtime: app role (no BYPASSRLS). Migrations: owner role. Defaults match docker-compose.
    database_url: str = "postgresql+psycopg://ruveqa_app:app-local@localhost:55432/ruveqalabs"
    migrations_database_url: str = (
        "postgresql+psycopg://ruveqa_owner:owner-local@localhost:55432/ruveqalabs"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
