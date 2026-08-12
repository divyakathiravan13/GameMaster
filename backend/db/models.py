"""
db/models.py — SQLAlchemy ORM models

Stage 0: Minimal model to verify database connectivity.
Models will be expanded in Stage 2 (game state) and Stage 3 (memory).

WHAT IS AN ORM MODEL?
A Python class that maps to a database table.
Each attribute maps to a column.
SQLAlchemy handles the SQL automatically.
"""

import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base


class HealthCheck(Base):
    """
    A minimal table to verify the database connection and ORM work correctly.
    This is only used for the Stage 0 database connectivity test.
    It will be removed or repurposed in later stages.
    """

    __tablename__ = "health_checks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    checked_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="ok")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

class Location(Base):
    __tablename__ = "locations"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # comma-separated connected location ids
    connected_locations: Mapped[str] = mapped_column(Text, nullable=False, default="")

class Player(Base):
    __tablename__ = "players"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    current_location_id: Mapped[str] = mapped_column(String(50), nullable=False)
    health: Mapped[int] = mapped_column(Integer, nullable=False, default=100)

class Item(Base):
    __tablename__ = "items"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    location_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    owner_id: Mapped[str | None] = mapped_column(String(50), nullable=True)

class MemoryEvent(Base):
    __tablename__ = "memory_events"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    player_id: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    importance_score: Mapped[float] = mapped_column(nullable=False, default=0.0)
    location_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    tags: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
