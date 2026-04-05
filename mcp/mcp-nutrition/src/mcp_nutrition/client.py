"""HTTP client for the nutrition backend."""

from __future__ import annotations

from types import TracebackType
from typing import Any

import httpx


class NutritionClient:
    """Async HTTP client for the nutrition backend API."""

    def __init__(self, base_url: str, api_key: str = ""):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> NutritionClient:
        headers: dict[str, str] = {}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0,
        )
        return self

    async def __aexit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc_val: BaseException | None,
        _exc_tb: TracebackType | None,
    ) -> None:
        if self._client:
            await self._client.aclose()

    async def log_meal(self, user_id: str, description: str) -> dict[str, Any]:
        """POST /meals/ — log a new meal."""
        if self._client is None:
            raise RuntimeError("Client not entered")
        resp = await self._client.post(
            "/meals/", json={"user_id": user_id, "description": description}
        )
        resp.raise_for_status()
        return resp.json()  # type: ignore[no-any-return]

    async def get_meals(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        """GET /meals/{user_id} — get recent meals for a user."""
        if self._client is None:
            raise RuntimeError("Client not entered")
        resp = await self._client.get(f"/meals/{user_id}", params={"limit": limit})
        resp.raise_for_status()
        return resp.json()  # type: ignore[no-any-return]
