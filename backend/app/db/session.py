from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db() -> None:
    """Create tables that don't exist yet (dev convenience; prod uses Alembic)."""
    async with engine.begin() as conn:
        # Advisory lock serializes DDL across multiple uvicorn workers.
        # Lock is released automatically when the transaction commits.
        await conn.execute(text("SELECT pg_advisory_xact_lock(1)"))
        from app.models import user, chat, message, memory, file  # noqa: F401
        await conn.run_sync(Base.metadata.create_all, checkfirst=True)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
