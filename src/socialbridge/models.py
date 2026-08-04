"""
socialbridge — Async messaging adapters for social platforms.

Pydantic models for normalized incoming and outgoing messages.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field


class IncomingMessage(BaseModel):
    """
    A normalized incoming message from any supported platform.

    Example:
        ```python
        msg = IncomingMessage(
            platform="whatsapp",
            sender_id="1234567890",
            receiver_id="phone_number_id",
            text="Hello!",
            metadata={"sender_name": "Umar"},
        )
        ```
    """

    platform: str = Field(description="Source platform: 'whatsapp', 'messenger', or 'instagram'")
    sender_id: str = Field(description="Platform-specific sender identifier (needed to reply)")
    receiver_id: str = Field(description="The identifier of our page/number that received the message")
    text: str = Field(default="", description="Text content of the message")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="When the message was received")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Platform-specific extras (sender_name, media_url, etc.)")
    raw: Optional[dict[str, Any]] = Field(default=None, description="Original raw webhook payload for advanced use cases")


class OutgoingMessage(BaseModel):
    """
    A normalized outgoing message to be sent via any supported platform.

    Example:
        ```python
        msg = OutgoingMessage(
            platform="whatsapp",
            receiver_id="phone_number_id",
            to="1234567890",
            text="Hello back!"
        )
        ```
    """

    platform: str = Field(description="Target platform: 'whatsapp', 'messenger', or 'instagram'")
    receiver_id: str = Field(description="The identity sending the message (e.g., page ID, phone number ID)")
    to: str = Field(description="The recipient's platform-specific user ID")
    text: str = Field(description="The text content of the message")


class SendResult(BaseModel):
    """
    Result returned after attempting to send a message.
    """

    success: bool = Field(description="Whether the message was sent successfully")
    error: Optional[str] = Field(default=None, description="Error message if the send failed")
    status_code: Optional[int] = Field(default=None, description="HTTP status code from the platform API")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Platform-specific response data (e.g., message_id)")
    raw_response: Optional[dict[str, Any]] = Field(default=None, description="Raw JSON response from the platform API")
