"""Integration fixtures: the *_test database (never the dev DB), owner and app connections."""

import argparse
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.engine import make_url

from app.core.config import get_settings

BACKEND_DIR = Path(__file__).resolve().parents[2]


def _test_url(url: str) -> str:
    u = make_url(url)
    return u.set(database=f"{u.database}_test").render_as_string(hide_password=False)


def _libpq(url: str) -> str:
    """SQLAlchemy URL -> plain libpq URL for psycopg."""
    return url.replace("postgresql+psycopg://", "postgresql://", 1)


OWNER_URL = _test_url(get_settings().migrations_database_url)
APP_URL = _test_url(get_settings().database_url)


def alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    cfg.cmd_opts = argparse.Namespace(x=[f"db_url={OWNER_URL}"])
    return cfg


@pytest.fixture(scope="session", autouse=True)
def migrated_db() -> None:
    """Fresh schema for the session: base -> head on the test database."""
    try:
        psycopg.connect(_libpq(OWNER_URL), connect_timeout=3).close()
    except psycopg.OperationalError as exc:
        pytest.exit(f"Test database unreachable ({exc}). Run `make up` first.", returncode=2)
    cfg = alembic_config()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")


@pytest.fixture
def owner() -> Iterator[psycopg.Connection]:
    with psycopg.connect(_libpq(OWNER_URL), autocommit=True) as conn:
        yield conn


@pytest.fixture
def app_conn() -> Iterator[psycopg.Connection]:
    with psycopg.connect(_libpq(APP_URL), autocommit=True) as conn:
        yield conn
