"""
db/seed.py — Seed the database with initial world state
"""
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from db.models import Location, Item, Player

logger = logging.getLogger(__name__)

async def seed_data(db: AsyncSession):
    # Check if data already exists
    result = await db.execute(select(Location).limit(1))
    if result.scalar_one_or_none():
        logger.info("Database already seeded, skipping.")
        return

    logger.info("Seeding database...")

    loc1 = Location(
        id="eldoria_square",
        name="Eldoria Town Square",
        description="The bustling center of Eldoria, complete with a fountain and merchant stalls.",
        connected_locations="tavern,library"
    )
    
    loc2 = Location(
        id="tavern",
        name="Whispering Hearth Tavern",
        description="A warm, noisy tavern smelling of roasted meat.",
        connected_locations="eldoria_square"
    )

    loc3 = Location(
        id="library",
        name="Eldoria Archive",
        description="A quiet, dusty library filled with ancient scrolls.",
        connected_locations="eldoria_square"
    )
    
    db.add_all([loc1, loc2, loc3])

    item1 = Item(
        id="silver_key",
        name="Silver Key",
        location_id="tavern",
        owner_id=None
    )
    item2 = Item(
        id="ancient_scroll",
        name="Ancient Scroll",
        location_id="library",
        owner_id=None
    )
    db.add_all([item1, item2])

    player = Player(
        id="player_1",
        name="The Wanderer",
        current_location_id="tavern",
        health=100
    )
    db.add(player)

    await db.commit()
    logger.info("Database successfully seeded.")
