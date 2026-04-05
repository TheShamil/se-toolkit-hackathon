"""WebSocket client for the nanobot agent gateway."""

import asyncio
import json
import logging
from typing import Any
from urllib.parse import urlencode

import websockets
from websockets.exceptions import ConnectionClosedError, WebSocketException

log = logging.getLogger(__name__)


class NanobotClientError(Exception):
    """Base class for nanobot client failures."""


class NanobotTimeoutError(NanobotClientError):
    """Raised when nanobot does not produce any response in time."""


class NanobotTransportError(NanobotClientError):
    """Raised when the websocket transport fails."""


class NanobotClient:
    """Forwards messages to the nanobot agent over WebSocket."""

    initial_response_timeout_s = 120
    trailing_response_timeout_s = 5

    def __init__(self, ws_url: str, access_key: str):
        self.ws_url = ws_url
        self.access_key = access_key

    async def ask(self, message: str) -> dict[str, Any]:
        """Send a message and return the agent's response.

        Returns a dict with at least ``type`` and ``content`` fields.
        """
        url = f"{self.ws_url}?{urlencode({'access_key': self.access_key})}"
        log.info("websocket_request", extra={"url": self.ws_url})
        try:
            async with websockets.connect(url, close_timeout=5) as ws:
                await ws.send(json.dumps({"content": message}))
                latest_response: dict[str, Any] | None = None

                while True:
                    timeout_s = (
                        self.trailing_response_timeout_s
                        if latest_response is not None
                        else self.initial_response_timeout_s
                    )
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=timeout_s)
                    except TimeoutError:
                        if latest_response is None:
                            raise NanobotTimeoutError(
                                "The AI agent did not reply in time."
                            ) from None
                        break

                    data: dict[str, Any] = json.loads(raw)
                    latest_response = data

                final_response = latest_response
                assert final_response is not None, "nanobot returned no response frames"

                # Backwards compat: if no type field, wrap as text
                if "type" not in final_response:
                    return {
                        "type": "text",
                        "content": final_response.get("content", ""),
                        "format": "markdown",
                    }
                return final_response
        except json.JSONDecodeError:
            log.exception("websocket_invalid_json")
            raise NanobotTransportError(
                "The AI agent returned an unreadable response."
            ) from None
        except ConnectionClosedError as exc:
            if exc.rcvd is not None and exc.rcvd.code == 4001:
                raise NanobotClientError(
                    "The bot access key was rejected by nanobot."
                ) from None
            log.exception("websocket_connection_closed")
            raise NanobotTransportError(
                "The connection to the AI agent closed unexpectedly."
            ) from None
        except (OSError, WebSocketException):
            log.exception("websocket_error")
            raise NanobotTransportError(
                "The connection to the AI agent failed."
            ) from None
