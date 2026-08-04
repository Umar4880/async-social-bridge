"""
chatbridge - Async messaging adapters for Meta platforms.

Abstract base class that all platform adapters must implement.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

import httpx

from chatbridge.models import SendResult


class BaseAdapter(ABC):
    """
    Abstract base class for all messaging platform adapters.
    
    Provides:
    - Async context manager support for proper client lifecycle
    - A shared httpx.AsyncClient builder
    - A standardized `send_text()` interface
    
    Example:
        ```python
        async with MyAdapter(access_token="...") as adapter:
            result = await adapter.send_text(receiver_id="...", to="...", text="Hello!")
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
    async def send_text(self, receiver_id: str, to: str, text: str) -> SendResult:
        """
        Send a text message to a user on the platform.
        
        Args:
            receiver_id: The account sending the message (page ID, phone number ID, etc.)
            to: The recipient's platform-specific user ID
            text: The text content to send
            
        Returns:
            SendResult with success status, message_id, and raw response
        """
        ...
