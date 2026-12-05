"""Alembic environment: async engine, owner role, metadata from every module's models.py."""

import asyncio
import importlib
import pkgutil
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection

import app.modules
from app.core.config import get_settings
from app.core.db import Base, make_engine

config = context.config
if config.config_file_name is not None:
    # Keep app loggers alive when migrations run in-process (tests, startup scripts).
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# Import every module's models.py so all tables are on Base.metadata (no hand-kept list).
for mod in pkgutil.iter_modules(app.modules.__path__):
    try:
        importlib.import_module(f"app.modules.{mod.name}.models")
    except ModuleNotFoundError as exc:
        if exc.name != f"app.modules.{mod.name}.models":
            raise  # a real import error inside models.py

target_metadata = Base.metadata


def _url() -> str:
    # Tests point migrations at the test database with: alembic -x db_url=...
    return context.get_x_argument(as_dictionary=True).get(
        "db_url", get_settings().migrations_database_url
    )


def _run(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def _run_async() -> None:
    engine = make_engine(_url())
    async with engine.connect() as connection:
        await connection.run_sync(_run)
    await engine.dispose()


if context.is_offline_mode():
    context.configure(url=_url(), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    asyncio.run(_run_async())
