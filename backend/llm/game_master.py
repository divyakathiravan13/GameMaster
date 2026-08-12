"""
llm/game_master.py — Orchestrates prompt formatting and LLM Turn Loop logic

This module:
1. Defines the base system guidelines and settings ("The town of Eldoria")
2. Assembles the player's action with system prompts
3. Gracefully generates mock responses if the Anthropic API key is not configured,
   ensuring the application remains fully testable without a paid API key.
"""

import logging
from typing import Dict, Any

from llm.client import llm_client
from llm.schemas import GameMasterResponse, Intent

logger = logging.getLogger(__name__)

# ============================================================
# Setting Guidelines
# ============================================================

SYSTEM_PROMPT = """You are a senior Game Master orchestrating a fantasy RPG adventure set in "The Town of Eldoria".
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

# ============================================================
# Mock responses (fallback when ANTHROPIC_API_KEY is not set)
# ============================================================

MOCK_DATABASE = {
    "tavern": {
        "narrative": (
            "You step into the Whispering Hearth Tavern. The air is thick with the scent of roasted meat, "
            "spilled ale, and wet wood. A few patrons sit in shadowed booths whispering. The bartender, "
            "a burly man with a scarred lip, wipes down the counter, eyeing you closely."
        ),
        "suggested_actions": ["Talk to the bartender", "Listen to the whispers in the corner", "Leave the tavern"],
        "action_type": "exploration",
        "event_tags": ["exploration", "tavern_entered"]
    },
    "library": {
        "narrative": (
            "You approach the stone building of the Eldoria Archive. The heavy oak doors are chained and locked "
            "shut. A tarnished brass plaque reads: 'Eldoria Archives — Closed by order of the Magistrate.' "
            "You spot a small glowing symbol etched into the lock plate."
        ),
        "suggested_actions": ["Examine the glowing symbol", "Try to break the chains", "Look for another entrance"],
        "action_type": "exploration",
        "event_tags": ["exploration", "library_locked"]
    },
    "default": {
        "narrative": (
            "You walk along the cobblestone streets of Eldoria. Lanterns cast long, flickering shadows against "
            "the stone houses. The town feels unusually quiet, as if hiding a secret."
        ),
        "suggested_actions": ["Go to the Whispering Hearth Tavern", "Walk to the Eldoria Archive", "Inspect the streets"],
        "action_type": "exploration",
        "event_tags": ["exploration", "streets"]
    }
}


def get_mock_response(player_action: str) -> GameMasterResponse:
    """
    Generate static structured responses based on keywords in player input.
    Provides a fallback interface during development if API key is missing.
    """
    action_lower = player_action.lower()

    if "tavern" in action_lower or "bar" in action_lower:
        data = MOCK_DATABASE["tavern"]
    elif "library" in action_lower or "archive" in action_lower:
        data = MOCK_DATABASE["library"]
    else:
        # Custom generation for arbitrary actions
        data = {
            "narrative": (
                f"You decide to: '{player_action}'. You scan your surroundings in Eldoria, taking note "
                "of the heavy silence. Your actions are observed, but nothing immediately blocks your path."
            ),
            "suggested_actions": [
                "Go to the tavern to find clues",
                "Inspect the locked library doors",
                "Ask a passing guard about Eldoria"
            ],
            "action_type": "exploration",
            "event_tags": ["custom_action"]
        }

    # Detect mock intents
    intents = []
    if "key" in action_lower or "take" in action_lower:
        intents.append(Intent(type="take_item", item_id="silver_key"))

    return GameMasterResponse(
        narrative=data["narrative"],
        suggested_actions=data["suggested_actions"],
        action_type=data["action_type"],
        event_tags=data["event_tags"],
        intents=intents
    )


# ============================================================
# Main Turn Orchestration
# ============================================================

async def process_player_turn(player_action: str, system_prompt: str = SYSTEM_PROMPT) -> Dict[str, Any]:
    """
    Orchestrates a single turn by passing the player's text to the LLM (or mock system).
    Returns a dictionary matching the GameMasterResponse schema plus API metadata.
    """
    logger.info(f"Processing player action: {player_action}")

    # If the key is not set, run in mock mode
    if not llm_client.is_configured:
        logger.info("Running turn processing in mock mode (no API key configured).")
        response = get_mock_response(player_action)
        return {
            "response": response.model_dump(),
            "mode": "mock",
            "message": "Warning: Running in mock mode. Add your ANTHROPIC_API_KEY in backend/.env for real Claude responses."
        }

    # Format the user message
    user_message = f"The player takes the following action: '{player_action}'"

    # Call Claude API
    try:
        response = await llm_client.get_structured_response(
            system_prompt=system_prompt,
            user_message=user_message,
            response_schema=GameMasterResponse
        )
        return {
            "response": response.model_dump(),
            "mode": "live",
            "message": None
        }
    except Exception as exc:
        logger.error(f"Failed to get LLM response: {exc}")
        # Fallback to mock on API failures
        response = get_mock_response(player_action)
        return {
            "response": response.model_dump(),
            "mode": "fallback",
            "message": f"API Error: {exc}. Falling back to mock engine response."
        }
