"""
db/database.py — SQLAlchemy database connection setup

WHAT IS SQLALCHEMY?
SQLAlchemy is a Python SQL toolkit and ORM (Object-Relational Mapper).
It lets us define Python classes (models) that map to database tables,
and write database queries in Python instead of raw SQL.

WHY ASYNC?
FastAPI is an async framework. Using async SQLAlchemy means our database
queries don't block the event loop, allowing the server to handle other
requests while waiting for the DB.

HOW THIS WORKS:
1. create_async_engine()  — creates a connection pool to the DB file
2. async_sessionmaker()   — factory that creates individual DB sessions
3. get_db()               — FastAPI dependency that gives each request its own session
4. init_db()              — creates all tables on startup
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from config import settings

logger = logging.getLogger(__name__)

# ============================================================
# Database Engine
# ============================================================

# For SQLite we use aiosqlite as the async driver.
# The URL looks like:  sqlite+aiosqlite:///./gamemaster.db
# We do a simple string replacement to ensure the async driver is specified.
_db_url = settings.database_url
if _db_url.startswith("sqlite:///") and "aiosqlite" not in _db_url:
    _db_url = _db_url.replace("sqlite:///", "sqlite+aiosqlite:///")

engine = create_async_engine(
    _db_url,
    # echo=True logs every SQL statement — useful during development
    echo=settings.debug,
    # SQLite-specific: allow the same connection to be used across threads
    connect_args={"check_same_thread": False} if "sqlite" in _db_url else {},
)

# ============================================================
# Session Factory
# ============================================================

# async_sessionmaker creates a factory for DB sessions.
# expire_on_commit=False means objects remain usable after a commit
# (important in async code where we return data after committing).
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ============================================================
# Base Class for ORM Models
# ============================================================

class Base(DeclarativeBase):
    """
    All SQLAlchemy ORM models inherit from this class.
    It keeps track of all table definitions so init_db() can create them.
    """
    pass


# ============================================================
# Database Initialization
# ============================================================

async def init_db() -> None:
    """
    Create all database tables defined in ORM models.

    This is called once at application startup.
    It is safe to call multiple times — SQLAlchemy uses CREATE TABLE IF NOT EXISTS.

    Import all model modules before calling this so their table definitions
    are registered with Base.metadata.
    """
    # Import models here to ensure they are registered with Base.metadata
    # We will add more imports as stages introduce new models
    from db import models as _  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database tables initialized successfully.")


# ============================================================
# FastAPI Dependency — Database Session
# ============================================================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides a database session per request.

    Usage in a route:
        async def my_route(db: AsyncSession = Depends(get_db)):
            ...

    The session is automatically closed after the request completes,
    even if an exception occurs.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
