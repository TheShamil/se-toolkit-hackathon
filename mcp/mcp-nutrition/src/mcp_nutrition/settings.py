"""Configuration for the MCP nutrition server."""

import os

from pydantic import BaseModel


class Settings(BaseModel):
    base_url: str = "http://localhost:8000"
    api_key: str = ""


def resolve_settings(base_url: str | None = None) -> Settings:
    """Resolve settings from environment variables."""
    return Settings(
        base_url=base_url
        or os.environ.get("NUTRITION_BACKEND_URL", "http://localhost:8000"),
        api_key=os.environ.get("NUTRITION_API_KEY", ""),
    )
