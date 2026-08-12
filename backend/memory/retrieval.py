"""
memory/retrieval.py — Retrieve short-term and long-term memories
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_
from db.models import MemoryEvent

async def get_short_term_memory(
    db: AsyncSession,
    player_id: str,
    limit: int = 5
) -> list[MemoryEvent]:
    """
    Retrieves the last N memory events sequentially (recency).
    """
    result = await db.execute(
        select(MemoryEvent)
        .where(MemoryEvent.player_id == player_id)
        .order_by(desc(MemoryEvent.created_at))
        .limit(limit)
    )
    # Return in chronological order
    memories = result.scalars().all()
    return list(reversed(memories))

async def get_long_term_memory(
    db: AsyncSession,
    player_id: str,
    location_id: str | None,
    importance_threshold: float = 0.5,
    limit: int = 5
) -> list[MemoryEvent]:
    """
    Retrieves high-importance memory events relevant to the player's current location.
    """
    if not location_id:
        return []

    result = await db.execute(
        select(MemoryEvent)
        .where(
            MemoryEvent.player_id == player_id,
            MemoryEvent.location_id == location_id,
            MemoryEvent.importance_score >= importance_threshold
        )
        .order_by(desc(MemoryEvent.importance_score), desc(MemoryEvent.created_at))
        .limit(limit)
    )
    return list(result.scalars().all())
