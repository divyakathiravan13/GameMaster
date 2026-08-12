"""
api/dependencies.py — Shared FastAPI dependencies

FastAPI's dependency injection system lets us declare reusable
logic (like getting a DB session or verifying auth) that gets
automatically injected into route handlers.

At Stage 0, this is minimal. It will grow as later stages add
authentication, rate limiting, and game session management.
"""

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from db.database import get_db


# Re-export get_db so routes can import from a single location
# This makes it easy to swap the DB dependency in tests
DatabaseSession = Depends(get_db)
