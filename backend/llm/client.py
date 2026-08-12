"""
llm/client.py — Anthropic API client setup and structured output generator

We use the Anthropic API to query Claude.
Instead of relying on Claude formatting raw text as JSON (which is fragile),
we use Anthropic's native tool calling capabilities. We pass the desired
Pydantic schema as a tool definition and instruct Claude that it must call
this tool to return its output. This guarantees structured, valid JSON responses.
"""

import json
import logging
from typing import Type, TypeVar
from pydantic import BaseModel
from anthropic import AsyncAnthropic, APIError

from config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class LLMClient:
    """
    Client for interacting with the Anthropic API.
    Handles key loading, connection pooling, and structured schema coercion.
    """

    def __init__(self) -> None:
        self.api_key = settings.anthropic_api_key
        self.model = settings.anthropic_model

        # Determine if we have a valid key
        self.is_configured = bool(self.api_key and "your_anthropic_api_key_here" not in self.api_key)

        # Initialize the Anthropic client if configured
        if self.is_configured:
            self.client = AsyncAnthropic(api_key=self.api_key)
        else:
            self.client = None
            logger.warning(
                "Anthropic API key is not configured or is the default placeholder. "
                "The application will run in MOCK mode."
            )

    async def get_structured_response(
        self,
        system_prompt: str,
        user_message: str,
        response_schema: Type[T]
    ) -> T:
        """
        Sends system and user prompts to Claude and forces the response to conform
        to `response_schema` by using Anthropic's tool-calling functionality.
        """
        if not self.is_configured:
            raise ValueError(
                "Anthropic API key is not configured. Please add a valid "
                "ANTHROPIC_API_KEY to your backend/.env file."
            )

        # 1. Convert the Pydantic schema into a tool definition
        schema_dict = response_schema.model_json_schema()
        tool_definition = {
            "name": "respond_to_player",
            "description": "Formulate a response to the player action matching the requested schema.",
            "input_schema": {
                "type": "object",
                "properties": schema_dict.get("properties", {}),
                "required": schema_dict.get("required", []),
            }
        }

        try:
            # 2. Call the Claude API
            # We force the model to use the tool by setting tool_choice = {"type": "tool", "name": "respond_to_player"}
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
                tools=[tool_definition],
                tool_choice={"type": "tool", "name": "respond_to_player"},
            )

            # 3. Extract the tool call arguments
            tool_use = None
            for content in response.content:
                if content.type == "tool_use" and content.name == "respond_to_player":
                    tool_use = content
                    break

            if not tool_use:
                raise ValueError("Claude failed to use the respond_to_player tool.")

            # 4. Parse and return coerced Pydantic object
            return response_schema.model_validate(tool_use.input)

        except APIError as exc:
            logger.error(f"Anthropic API Error: {exc}")
            raise RuntimeError(f"Anthropic API request failed: {exc}")
        except Exception as exc:
            logger.error(f"Unexpected error in LLM client: {exc}")
            raise


# Singleton instance
llm_client = LLMClient()
