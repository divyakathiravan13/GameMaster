"""
engine/game_state.py — In-memory representation of the world
"""

from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select

from db.models import Player, Location, Item

class GameState(BaseModel):
    player_id: str
    player_name: str
    player_health: int
    current_location_id: str
    current_location_name: str
    current_location_description: str
    connected_locations: List[str]
    visible_items: List[dict]
    player_inventory: List[dict]

class GameStateManager:
    def __init__(self, db: Session):
        self.db = db

    async def get_player_state(self, player_id: str) -> GameState:
        result = await self.db.execute(select(Player).where(Player.id == player_id))
        player = result.scalar_one_or_none()
        if not player:
            raise ValueError(f"Player {player_id} not found")

        result = await self.db.execute(select(Location).where(Location.id == player.current_location_id))
        location = result.scalar_one_or_none()
        if not location:
            raise ValueError(f"Location {player.current_location_id} not found")

        result = await self.db.execute(select(Item).where(Item.location_id == location.id))
        items_in_loc = result.scalars().all()
        visible_items = [{"id": i.id, "name": i.name} for i in items_in_loc]

        result = await self.db.execute(select(Item).where(Item.owner_id == player.id))
        items_in_inv = result.scalars().all()
        player_inventory = [{"id": i.id, "name": i.name} for i in items_in_inv]

        connected = [loc.strip() for loc in location.connected_locations.split(",") if loc.strip()]

        return GameState(
            player_id=player.id,
            player_name=player.name,
            player_health=player.health,
            current_location_id=location.id,
            current_location_name=location.name,
            current_location_description=location.description,
            connected_locations=connected,
            visible_items=visible_items,
            player_inventory=player_inventory,
        )
