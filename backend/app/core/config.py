"""Settings loaded from environment variables (pydantic-settings)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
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

    # Sessions live in Redis (server-side; "sign out everywhere" takes effect at once).
    redis_url: str = "redis://localhost:6379/0"

    # Session cookie. Secure stays on everywhere except plain-http tests.
    session_cookie_name: str = "rq_session"
    session_cookie_secure: bool = True
    # Laptop sessions (Auth tab §4): 30 min idle, 12 h hard limit (one shift plus overlap).
    session_idle_minutes: int = 30
    session_max_hours: int = 12

    # Object storage (ADR-007): SeaweedFS S3 locally, AWS S3 in prod. "memory" is for tests.
    storage_backend: Literal["s3", "memory"] = "s3"
    s3_endpoint_url: str | None = "http://localhost:8333"
    s3_region: str = "ap-south-1"
    s3_bucket: str = "ruveqalabs-local"
    s3_access_key_id: str | None = "ruveqa-local"
    s3_secret_access_key: str | None = "ruveqa-local-secret"  # noqa: S105 - local default

    # Imports: largest accepted plant export.
    import_max_mb: int = 50

    # Employee ID sign-in (ADR-012). The pepper keys the stored HMAC of every Employee ID; it
    # must be a real secret outside local/test, and changing it voids every issued ID.
    login_id_pepper: str = "local-only-employee-id-pepper"
    # A wrong Employee ID names no user to lock, so wrong tries are capped per IP instead.
    sign_in_ip_attempts: int = 10
    sign_in_ip_window_minutes: int = 15

    # Lockout (Auth tab §5): 5 wrong attempts in a row -> locked 15 minutes.
    lockout_attempts: int = 5
    lockout_minutes: int = 15

    # AI gateway (ADR-005, D-003). Provider "anthropic" calls the Anthropic Messages API; "fake"
    # returns canned drafts (tests, evals offline); empty = AI off (the 8D shows "AI unavailable").
    llm_provider: Literal["", "anthropic", "fake"] = ""
    llm_api_key: str | None = None
    llm_model: str = "claude-sonnet-5-5"  # reasoning: D4 root cause (Sonnet for cost, 14 Dec)
    llm_model_fast: str = "claude-haiku-5-5"  # wording: D2 problem statement
    llm_timeout_seconds: int = 120
    # Per-tenant guard: LLM tokens (in + out) allowed per calendar month.
    llm_monthly_token_cap: int = 2_000_000

    # Reminder emails (core/mail.py). Empty SMTP_URL = email is off and nothing is sent.
    smtp_url: str = ""
    email_from: str = "no-reply@ruveqalabs.com"
    app_url: str = "http://localhost:3000"  # where the link in an email points

    # Error alerts (core/alerts.py): an email per kind of unhandled API error. Needs SMTP_URL too.
    alert_email: str = ""
    alert_every_minutes: int = 15

    @model_validator(mode="after")
    def _real_pepper_outside_local(self) -> "Settings":
        if self.app_env in ("staging", "prod") and self.login_id_pepper.startswith("local-only"):
            raise ValueError("LOGIN_ID_PEPPER must be set to a secret in staging and prod")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
