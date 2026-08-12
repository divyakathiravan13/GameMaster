"""
memory/store.py — Saving memory events to the database
"""

import logging
from sqlalchemy.ext.asyncio import AsyncSession
from db.models import MemoryEvent
from memory.importance import score_importance

logger = logging.getLogger(__name__)

async def store_memory(
    db: AsyncSession,
    player_id: str,
    description: str,
    location_id: str | None,
    tags: list[str]
) -> MemoryEvent:
    """
    Computes importance and saves a memory event to the database.
    """
    importance = score_importance(description, tags)
    
    memory_event = MemoryEvent(
        player_id=player_id,
        description=description,
        importance_score=importance,
        location_id=location_id,
        tags=",".join(tags)
    )
    
    db.add(memory_event)
    # We do NOT commit here; the turn_processor handles the transaction commit.
    logger.info(f"Memory Saved: '{description}' [Importance: {importance}]")
    return memory_event
