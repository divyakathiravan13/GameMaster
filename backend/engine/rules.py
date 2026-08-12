"""
engine/rules.py — Validates whether an LLM-proposed intent is allowed
"""

import logging
from engine.game_state import GameState

logger = logging.getLogger(__name__)

def validate_intent(intent: dict, state: GameState) -> bool:
    """
    Validates a single intent against the current game state.
    Returns True if valid, False otherwise.
    """
    intent_type = intent.get("type")
    
    if intent_type == "take_item":
        item_id = intent.get("item_id")
        if not item_id:
            logger.warning("take_item intent missing item_id")
            return False
            
        # Verify item is in the current location
        is_present = any(item["id"] == item_id for item in state.visible_items)
        if not is_present:
            logger.warning(f"Engine validation failed: Player tried to take '{item_id}', but it is not at location '{state.current_location_id}'")
            return False
        return True
        
    elif intent_type == "move_to":
        target_loc = intent.get("location_id")
        if not target_loc:
            logger.warning("move_to intent missing location_id")
            return False
            
        if target_loc not in state.connected_locations:
            logger.warning(f"Engine validation failed: Player tried to move to '{target_loc}', which is not connected to '{state.current_location_id}'")
            return False
        return True

    # Unknown intents are rejected by default for safety
    logger.warning(f"Unknown intent type '{intent_type}' rejected.")
    return False
