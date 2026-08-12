"""
engine/turn_processor.py — Main game loop for a player's turn
"""

import logging
from sqlalchemy.orm import Session

from engine.game_state import GameStateManager
from engine.rules import validate_intent
from engine.actions import apply_intent
from llm.game_master import process_player_turn as llm_process_turn
from llm.prompts import compile_system_prompt
from memory.retrieval import get_short_term_memory, get_long_term_memory
from memory.store import store_memory

logger = logging.getLogger(__name__)

async def process_turn(db: Session, player_id: str, action_str: str) -> dict:
    """
    1. Load state
    2. Retrieve memories (short & long term)
    3. Compile system prompt
    4. Get LLM response
    5. Validate intents
    6. Apply valid intents to DB
    7. Save player actions and outcomes to memory
    """
    state_mgr = GameStateManager(db)
    
    # 1. Load current game state
    state = await state_mgr.get_player_state(player_id)
    
    # 2. Retrieve memories
    short_term = await get_short_term_memory(db, player_id, limit=5)
    long_term = await get_long_term_memory(db, player_id, state.current_location_id, limit=5)
    
    # 3. Compile dynamic prompt context
    system_prompt = compile_system_prompt(state, short_term, long_term)
    
    # 4. Call LLM with the custom prompt
    llm_result = await llm_process_turn(action_str, system_prompt=system_prompt)
    
    response_data = llm_result.get("response", {})
    intents = response_data.get("intents", [])
    narrative = response_data.get("narrative", "")
    event_tags = response_data.get("event_tags", [])
    action_type = response_data.get("action_type", "exploration")
    
    validated_intents = []
    rejected_intents = []
    
    # 5. Engine Validation
    for intent in intents:
        if not isinstance(intent, dict):
            intent_dict = intent.model_dump() if hasattr(intent, "model_dump") else dict(intent)
        else:
            intent_dict = intent

        if validate_intent(intent_dict, state):
            validated_intents.append(intent_dict)
        else:
            rejected_intents.append(intent_dict)
            
    # 6. Apply Valid Intents
    if validated_intents:
        for intent_dict in validated_intents:
            await apply_intent(db, intent_dict, player_id)
            
    # 7. Store memories (Save both player action and narrative outcome)
    # Store player command as an event
    await store_memory(
        db,
        player_id=player_id,
        description=f"Player action: {action_str}",
        location_id=state.current_location_id,
        tags=["player_action"] + event_tags
    )
    # Store narrator outcome as an event
    await store_memory(
        db,
        player_id=player_id,
        description=f"Story outcome: {narrative}",
        location_id=state.current_location_id,
        tags=["narrative_outcome"] + event_tags
    )
    
    # Commit DB transaction for all valid intents & memories
    await db.commit()
    
    message = llm_result.get("message")
    if rejected_intents:
        rejection_msg = "Engine rejected some actions as invalid."
        message = f"{message} | {rejection_msg}" if message else rejection_msg
    
    return {
        "narrative": narrative,
        "suggested_actions": response_data.get("suggested_actions", []),
        "action_type": action_type,
        "event_tags": event_tags,
        "intents": validated_intents,
        "mode": llm_result.get("mode", "unknown"),
        "message": message
    }
