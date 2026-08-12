"""
api/routes/health.py — Health check endpoints

These endpoints let:
1. Operations teams verify the service is running
2. The frontend verify the backend connection
3. Stage 0 acceptance criteria be tested

WHAT IS A HEALTH CHECK?
A simple endpoint that responds with a known, predictable payload.
If it responds, the server process is alive and the DB connection works.
"""

import logging

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["health"])


# ============================================================
# Response Schemas
# ============================================================

class HealthResponse(BaseModel):
    """Basic health check response."""
    status: str
    message: str


class DetailedHealthResponse(BaseModel):
    """Detailed health check response including subsystem status."""
    status: str
    message: str
    database: str
    version: str
    environment: str


# ============================================================
# Endpoints
# ============================================================

@router.get(
    "",
    response_model=HealthResponse,
    summary="Basic health check",
    description="Returns 'ok' if the server is running.",
)
async def health_check() -> HealthResponse:
    """
    Basic health check. Does NOT query the database.
    If this endpoint responds, the server process is alive.
    """
    return HealthResponse(status="ok", message="AI Game Master is running.")


@router.get(
    "/detailed",
    response_model=DetailedHealthResponse,
    summary="Detailed health check",
    description="Returns server status including database connectivity.",
)
async def detailed_health_check(
    db: AsyncSession = Depends(get_db),
) -> DetailedHealthResponse:
    """
    Detailed health check that verifies:
    1. Server is running
    2. Database connection is alive
    """
    from config import settings

    # Test database connectivity with a trivial query
    db_status = "unknown"
    try:
        await db.execute(text("SELECT 1"))
        db_status = "ok"
        logger.debug("Database health check passed.")
    except Exception as exc:
        db_status = f"error: {exc}"
        logger.error("Database health check failed: %s", exc)

    overall_status = "ok" if db_status == "ok" else "degraded"

    return DetailedHealthResponse(
        status=overall_status,
        message="AI Game Master backend.",
        database=db_status,
        version="0.1.0-stage0",
        environment=settings.environment,
    )
