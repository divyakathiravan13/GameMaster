"""
main.py — FastAPI application entry point

This is the root of the backend application.

HOW FASTAPI WORKS:
FastAPI is an ASGI (Asynchronous Server Gateway Interface) web framework.
- You define routes using decorators (@app.get, @app.post, etc.)
- Each route is an async function that returns a response
- FastAPI handles request parsing, validation, and serialization automatically
- Uvicorn is the ASGI server that actually runs the app

WHAT IS LIFESPAN?
The lifespan context manager replaces the old @app.on_event("startup") pattern.
Code before `yield` runs on startup; code after `yield` runs on shutdown.
We use it to initialize the database tables before the first request arrives.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from db.database import init_db
from api.routes import health as health_router
from api.routes import game as game_router

# ============================================================
# Logging Configuration
# ============================================================

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# ============================================================
# Lifespan — Startup and Shutdown
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Runs on startup (before yield) and shutdown (after yield).

    Startup tasks:
    - Initialize database tables

    We do NOT create seed data here in Stage 0.
    World data will be seeded in Stage 2.
    """
    logger.info("=" * 60)
    logger.info("AI Game Master — Starting up")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database: {settings.database_url}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info("=" * 60)

    # Initialize database — creates tables if they don't exist
    await init_db()
    logger.info("Database initialized.")

    # Seed the database for Stage 2
    from db.database import AsyncSessionLocal
    from db.seed import seed_data
    async with AsyncSessionLocal() as session:
        await seed_data(session)

    yield  # Application runs here

    # ---- Shutdown ----
    logger.info("AI Game Master — Shutting down.")


# ============================================================
# FastAPI Application
# ============================================================

app = FastAPI(
    title="AI Game Master",
    description=(
        "An interactive text-based RPG where Claude acts as the Game Master. "
        "The LLM proposes; the engine validates; the database persists."
    ),
    version="0.1.0",
    docs_url="/docs",        # Swagger UI
    redoc_url="/redoc",      # ReDoc UI
    lifespan=lifespan,
)


# ============================================================
# CORS Middleware
# ============================================================

# CORS (Cross-Origin Resource Sharing) allows the frontend (running at
# localhost:5173) to make API requests to the backend (localhost:8000).
# Browsers block cross-origin requests by default for security reasons.
# This middleware adds the headers that tell browsers: "this is allowed."
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:5173",   # Vite default
        "http://127.0.0.1:5173",
        "http://localhost:3000",   # fallback
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Routers
# ============================================================

# /health and /health/detailed
app.include_router(health_router.router)

# Game turn loops router (Stage 1+)
app.include_router(game_router.router)



# ============================================================
# Root endpoint
# ============================================================

@app.get("/", tags=["root"])
async def root() -> dict:
    """Root endpoint — useful for quickly checking if the server is alive."""
    return {
        "name": "AI Game Master",
        "version": "0.1.0",
        "stage": "0 — Project Scaffolding",
        "docs": "/docs",
        "health": "/health",
    }


# ============================================================
# Dev entry point
# ============================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="debug" if settings.debug else "info",
    )
