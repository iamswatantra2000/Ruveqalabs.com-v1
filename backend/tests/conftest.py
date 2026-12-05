"""Shared DB fixtures. Only tests that ask for `owner` / `app_conn` / `migrated_db` need Postgres;
unit tests run without it. Everything targets the *_test database."""

from collections.abc import Iterator

import psycopg
import pytest
import redis
from alembic import command

from tests.helpers import APP_URL, OWNER_URL, TEST_REDIS, alembic_config, libpq


@pytest.fixture(scope="session")
def migrated_db() -> None:
    """Fresh schema once per session: base -> head on the test database."""
    try:
        psycopg.connect(libpq(OWNER_URL), connect_timeout=3).close()
    except psycopg.OperationalError as exc:
        pytest.exit(f"Test database unreachable ({exc}). Run `make up` first.", returncode=2)
    cfg = alembic_config()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")


@pytest.fixture
def owner(migrated_db: None) -> Iterator[psycopg.Connection]:
    with psycopg.connect(libpq(OWNER_URL), autocommit=True) as conn:
        yield conn


@pytest.fixture
def app_conn(migrated_db: None) -> Iterator[psycopg.Connection]:
    with psycopg.connect(libpq(APP_URL), autocommit=True) as conn:
        yield conn


@pytest.fixture
def r() -> Iterator[redis.Redis]:
    """Redis db 15, emptied before and after each test."""
    client = redis.Redis.from_url(TEST_REDIS, decode_responses=True)
    client.flushdb()
    yield client
    client.flushdb()
    client.close()
