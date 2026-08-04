"""
socialbridge — Async messaging adapters for social platforms.

Abstract base classes for adapters (sending) and parsers (receiving).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import httpx

from socialbridge.models import IncomingMessage, OutgoingMessage, SendResult


class BaseAdapter(ABC):
    """
    Abstract base class for all platform adapters (sending side).

    Provides:
    - Async context manager for proper httpx.AsyncClient lifecycle
    - A standardized send_text_message() interface

    Subclass this to add a new platform (e.g., TelegramAdapter).

    Example:
        ```python
        async with MetaAdapter(access_token="...") as adapter:
            msg = OutgoingMessage(
                platform="whatsapp",
                receiver_id="phone_number_id",
                to="sender_id",
                text="Hello!"
            )
            result = await adapter.send_text_message(msg)
        ```
    """

    def __init__(self, access_token: str, base_url: str, timeout: float = 30.0):
        self.access_token = access_token
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=timeout,
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        """Close the underlying HTTP client. Called automatically when using `async with`."""
        await self._client.aclose()

    @abstractmethod
    async def send_text_message(self, message: OutgoingMessage) -> SendResult:
        """
        Send a text message to a user on the platform.

        Args:
            message: The OutgoingMessage payload.

        Returns:
            SendResult with success status, metadata, and raw response.
        """
        ...


class BaseParser(ABC):
    """
    Abstract base class for all platform webhook parsers (receiving side).

    Subclass this to add a new platform parser (e.g., TelegramParser).

    Example:
        ```python
        parser = MetaParser()
        messages = parser.parse(payload)
        for msg in messages:
            print(f"{msg.platform}: {msg.sender_id} said '{msg.text}'")
        ```
    """

    @abstractmethod
    def parse(self, payload: dict) -> list[IncomingMessage]:
        """
        Parse a raw webhook payload into normalized IncomingMessage objects.

        Args:
            payload: The raw JSON body from the platform's webhook POST request.

        Returns:
            A list of IncomingMessage objects extracted from the payload.

        Raises:
            ParseError: If the payload structure is unrecognizable.
        """
        ...
