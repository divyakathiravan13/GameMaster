"""
engine/actions.py — Applies valid intents to the database state
"""

import logging
from sqlalchemy.orm import Session
from sqlalchemy import select

from db.models import Player, Item, Location

logger = logging.getLogger(__name__)

async def apply_intent(db: Session, intent: dict, player_id: str) -> None:
    """
    Applies a validated intent to the database.
    Assumes `rules.validate_intent` has already passed.
    """
    intent_type = intent.get("type")
    
    if intent_type == "take_item":
        item_id = intent.get("item_id")
        result = await db.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if item:
            item.location_id = None
            item.owner_id = player_id
            logger.info(f"Engine Action: {player_id} took item {item_id}")
            
    elif intent_type == "move_to":
        target_loc = intent.get("location_id")
        result = await db.execute(select(Player).where(Player.id == player_id))
        player = result.scalar_one_or_none()
        if player:
            player.current_location_id = target_loc
            logger.info(f"Engine Action: {player_id} moved to {target_loc}")
