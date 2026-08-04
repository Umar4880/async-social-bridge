"""
chatbridge - Async messaging adapters for Meta platforms.

Pydantic models for normalized incoming and outgoing messages.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field

class Metadata(BaseModel):
    """

    """
class IncomingMessage(BaseModel):
    """
    A normalized incoming message from any supported platform.
    
    Example:
        ```python
        msg = IncomingMessage(
            platform="whatsapp",
            text="Hello!",
            metadata={
                "sender_id": "1234567890",
                "receiver_id": "phone_number_id",
                "sender_name": "Umar"
            }
        )
        ```
    """

    platform: str = Field(description="Source platform: 'whatsapp', 'messenger', or 'instagram'")
    text: str = Field(default="", description="Text content of the message")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="When the message was received")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Platform-specific metadata (sender_id, receiver_id, names, etc.)")
    raw: Optional[dict[str, Any]] = Field(default=None, description="Original raw webhook payload for advanced use cases")


class SendResult(BaseModel):
    """
    Result returned after attempting to send a message.
    """

    success: bool = Field(description="Whether the message was sent successfully")
    error: Optional[str] = Field(default=None, description="Error message if the send failed")
    status_code: Optional[int] = Field(default=None, description="HTTP status code from the platform API")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Platform-specific response data (e.g., message_id)")
    raw_response: Optional[dict[str, Any]] = Field(default=None, description="Raw JSON response from the platform API")
