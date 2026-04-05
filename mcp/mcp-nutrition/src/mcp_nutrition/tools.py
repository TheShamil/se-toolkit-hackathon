"""Tool schemas, handlers, and registry for the nutrition MCP server."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from typing import Any

from mcp.types import Tool
from pydantic import BaseModel, Field

from mcp_nutrition.client import NutritionClient


class NoArgs(BaseModel):
    """Empty input model for tools that only need server-side configuration."""


class LogMealArgs(BaseModel):
    user_id: str = Field(description="User identifier, e.g. Telegram user ID.")
    description: str = Field(
        description="Description of the meal, e.g. 'chicken rice vegetables'."
    )


class GetMealHistoryArgs(BaseModel):
    user_id: str = Field(description="User identifier.")
    limit: int = Field(
        default=20, ge=1, le=100, description="Max meals to return (default 20)."
    )


class GetNutritionAdviceArgs(BaseModel):
    user_id: str = Field(description="User identifier.")


ToolPayload = (
    BaseModel | Sequence[BaseModel] | str | list[dict[str, Any]] | dict[str, Any]
)
ToolHandler = Callable[[NutritionClient, BaseModel], Awaitable[ToolPayload]]


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    model: type[BaseModel]
    handler: ToolHandler

    def as_tool(self) -> Tool:
        schema = self.model.model_json_schema()
        schema.pop("$defs", None)
        schema.pop("title", None)
        return Tool(name=self.name, description=self.description, inputSchema=schema)


async def _log_meal(client: NutritionClient, args: LogMealArgs) -> ToolPayload:
    """Save a meal entry for a user."""
    result = await client.log_meal(args.user_id, args.description)
    return f"Meal logged successfully. ID: {result.get('id')}"


async def _get_meal_history(
    client: NutritionClient, args: GetMealHistoryArgs
) -> ToolPayload:
    """Get recent meal history for a user."""
    meals = await client.get_meals(args.user_id, limit=args.limit)
    if not meals:
        return "No meals found for this user."
    return meals


async def _get_nutrition_advice(
    client: NutritionClient, args: GetNutritionAdviceArgs
) -> ToolPayload:
    """Get meal history for AI-powered nutrition advice. Returns history for the agent to analyze."""
    meals = await client.get_meals(args.user_id, limit=50)
    if not meals:
        return "No meal history found. Ask the user to log some meals first."
    return meals


TOOL_SPECS = (
    ToolSpec(
        "log_meal",
        "Save a meal entry for a user. Use this when the user describes what they ate.",
        LogMealArgs,
        _log_meal,
    ),
    ToolSpec(
        "get_meal_history",
        "Get recent meal history for a user. Returns a list of meal entries.",
        GetMealHistoryArgs,
        _get_meal_history,
    ),
    ToolSpec(
        "get_nutrition_advice",
        "Get a user's meal history for AI analysis. Use this before giving nutrition advice.",
        GetNutritionAdviceArgs,
        _get_nutrition_advice,
    ),
)

TOOLS_BY_NAME = {spec.name: spec for spec in TOOL_SPECS}
