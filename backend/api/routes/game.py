"""
api/routes/game.py — Game endpoints for player turns and actions

Stage 1 endpoint:
POST /api/game/action — receives player input, passes it to the Game Master,
and returns structured narration, tags, suggested actions, and engine intents.
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from engine.turn_processor import process_turn
from api.dependencies import DatabaseSession

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/game", tags=["game"])


# ============================================================
# Request/Response Schemas
# ============================================================

class PlayerActionRequest(BaseModel):
    action: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The natural language action string entered by the player.",
        examples=["I enter the tavern and inspect the bar."]
    )
    player_id: str = Field(
        default="player_1", # Hardcoded for now
        description="The ID of the player taking the action."
    )


class GameActionResponse(BaseModel):
    narrative: str
    suggested_actions: list[str]
    action_type: str
    event_tags: list[str]
    intents: list[dict]
    mode: str = Field(
        ...,
        description="The execution mode: 'live' (Claude API) or 'mock' (local fallback)"
    )
    message: str | None = Field(
        default=None,
        description="System warnings or error messages to display to the developer/player"
    )


# ============================================================
# Route Handlers
# ============================================================

@router.post(
    "/action",
    response_model=GameActionResponse,
    summary="Submit a player action",
    description="Processes player free-text input and returns structured story updates."
)
async def submit_action(
    payload: PlayerActionRequest,
    db: AsyncSession = DatabaseSession
) -> GameActionResponse:
    """
    Submits a player natural language action.
    Triggers the prompt-compilation and LLM turn loops.
    """
    action_str = payload.action.strip()
    player_id = payload.player_id

    try:
        result = await process_turn(db, player_id, action_str)

        return GameActionResponse(
            narrative=result["narrative"],
            suggested_actions=result["suggested_actions"],
            action_type=result["action_type"],
            event_tags=result["event_tags"],
            intents=result["intents"],
            mode=result["mode"],
            message=result["message"]
        )
    except Exception as exc:
        logger.error(f"Error handling player action request: {exc}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing your action: {str(exc)}"
        )
