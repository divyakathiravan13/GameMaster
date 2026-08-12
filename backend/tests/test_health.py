"""
tests/test_health.py — Stage 0 acceptance tests

Tests the /health and /health/detailed endpoints.

HOW THESE TESTS WORK:
- pytest-asyncio lets us write async test functions
- httpx.AsyncClient allows us to make HTTP requests to the FastAPI app in-process
- We use app.router directly so no real server needs to be running
- The 'transport=ASGITransport(app=app)' line wires the client to the app

WHY TEST THE HEALTH ENDPOINT?
If /health doesn't respond:
- The server crashed on startup
- A startup dependency (DB, config) failed
- A required package is missing

This is the simplest possible test and the first thing to pass.
"""

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from main import app


# ============================================================
# Test Fixtures
# ============================================================

@pytest_asyncio.fixture
async def client():
    """
    Create an async HTTP test client connected to the FastAPI app.
    Uses httpx with ASGITransport — no real HTTP server needed.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as ac:
        yield ac


# ============================================================
# Tests
# ============================================================

@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Root endpoint should return app metadata."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "AI Game Master"
    assert "stage" in data
    assert "health" in data


@pytest.mark.asyncio
async def test_health_basic(client: AsyncClient):
    """
    ACCEPTANCE CRITERION: /health returns status 'ok'.
    """
    response = await client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "ok", f"Expected 'ok', got: {data['status']}"
    assert "message" in data


@pytest.mark.asyncio
async def test_health_detailed(client: AsyncClient):
    """
    ACCEPTANCE CRITERION: /health/detailed returns database status.
    """
    response = await client.get("/health/detailed")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] in ("ok", "degraded")
    assert "database" in data
    assert "version" in data
    assert "environment" in data


@pytest.mark.asyncio
async def test_health_detailed_db_ok(client: AsyncClient):
    """
    ACCEPTANCE CRITERION: Database connection works.
    The detailed health check should report database='ok'.
    """
    response = await client.get("/health/detailed")
    assert response.status_code == 200

    data = response.json()
    assert data["database"] == "ok", (
        f"Database connection failed. Got: {data['database']}"
    )
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_cors_headers_present(client: AsyncClient):
    """
    ACCEPTANCE CRITERION: CORS headers are present so frontend can connect.
    """
    response = await client.options(
        "/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    # CORS preflight should succeed (200 or 204)
    assert response.status_code in (200, 204)
