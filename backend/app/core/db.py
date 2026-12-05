"""Database engine, sessions and the tenant-scoped transaction helper."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.tenancy import TenantContext, apply_tenant_context

# Stable constraint names, so Alembic migrations can drop/alter them by name.
NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Shared declarative base. Each module declares only its own tables on it."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


Sessions = async_sessionmaker[AsyncSession]


def make_engine(url: str) -> AsyncEngine:
    return create_async_engine(url, pool_pre_ping=True)


def make_sessionmaker(engine: AsyncEngine) -> Sessions:
    return async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def tenant_transaction(sessions: Sessions, ctx: TenantContext) -> AsyncIterator[AsyncSession]:
    """The only way repositories touch tenant data: one transaction, bound to one tenant.

    Commits on success, rolls back on error; either way the tenant setting ends with it.
    """
    async with sessions() as session, session.begin():
        await apply_tenant_context(session, ctx)
        yield session


@asynccontextmanager
async def unscoped_transaction(sessions: Sessions) -> AsyncIterator[AsyncSession]:
    """A transaction with NO tenant: RLS shows zero rows. Only for pre-sign-in lookups."""
    async with sessions() as session, session.begin():
        yield session
