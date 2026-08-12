"""
llm/prompts.py — Compiles prompt contexts for the LLM
"""

from engine.game_state import GameState
from db.models import MemoryEvent

def compile_system_prompt(state: GameState, short_term: list[MemoryEvent], long_term: list[MemoryEvent]) -> str:
    """
    Compiles dynamic context (state & memories) into a single system prompt.
    """
    # 1. Base Game Master Persona
    prompt = """You are a senior Game Master orchestrating a fantasy RPG adventure set in "The Town of Eldoria".
The player is exploring Eldoria, a mysterious town nestled against a dark forest, known for its secret-filled tavern,
its locked library, and the eerie ruins just outside its walls.

Your job:
1. Narrate the outcome of the player's action in a vivid, high-quality dark fantasy style.
2. Maintain spatial and logical consistency. Do not let the player teleport or possess items they haven't taken.
3. Suggest exactly 3 next actions that are highly relevant to their current situation.
4. Classify the action category (exploration, combat, dialogue, puzzle, etc.).
5. Produce event tags.
6. Propose logical state-changing intents if applicable (e.g., if the player takes a key, propose 'take_item' with 'silver_key').

IMPORTANT RULES:
- You must ONLY return your response through the `respond_to_player` tool.
- Do not let the player acquire items instantly without inspecting/searching.
- Never write directly to the database or modify state yourself. You propose; the engine validates.
"""

    # 2. Dynamic World State Context
    prompt += f"\n--- CURRENT STATE ---\n"
    prompt += f"Player Name: {state.player_name}\n"
    prompt += f"Health: {state.player_health}/100\n"
    prompt += f"Location: {state.current_location_name} ({state.current_location_id})\n"
    prompt += f"Location Description: {state.current_location_description}\n"
    
    inv_str = ", ".join([i["name"] for i in state.player_inventory]) if state.player_inventory else "None"
    prompt += f"Inventory: {inv_str}\n"
    
    items_str = ", ".join([i["name"] for i in state.visible_items]) if state.visible_items else "None"
    prompt += f"Visible items here: {items_str}\n"
    
    # 3. Memory Retention Context
    if short_term:
        prompt += "\n--- RECENT HISTORY (Short-Term Memory) ---\n"
        for mem in short_term:
            prompt += f"- {mem.description}\n"

    if long_term:
        prompt += "\n--- RELEVANT PAST EVENTS (Long-Term Memory) ---\n"
        for mem in long_term:
            prompt += f"- {mem.description}\n"

    return prompt
