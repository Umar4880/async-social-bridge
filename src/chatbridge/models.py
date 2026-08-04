"""
chatbridge - Async messaging adapters for Meta platforms.

Pydantic models for normalized incoming and outgoing messages.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field


class IncomingMessage(BaseModel):
    """
    A normalized incoming message from any supported platform.
    
    Regardless of whether the message came from WhatsApp, Messenger, or Instagram,
    this model provides a single, consistent interface.
    
    Example:
        ```python
        from chatbridge.models import IncomingMessage
        
        msg = IncomingMessage(
            platform="whatsapp",
            sender_id="1234567890",
            receiver_id="phone_number_id",
            text="Hello!",
            sender_name="Umar",
        )
        ```
    """

    platform: str = Field(description="Source platform: 'whatsapp', 'messenger', or 'instagram'")
    sender_id: str = Field(description="Platform-specific sender identifier")
    receiver_id: str = Field(description="Platform-specific receiver identifier (page ID, phone number ID, etc.)")
    text: str = Field(default="", description="Text content of the message")
    sender_name: Optional[str] = Field(default=None, description="Display name of the sender, if available")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="When the message was received")
    raw: Optional[dict[str, Any]] = Field(default=None, description="Original raw webhook payload for advanced use cases")


class SendResult(BaseModel):
    """
    Result returned after attempting to send a message.
    
    Example:
        ```python
        result = await adapter.send_text(page_id="...", to="...", text="Hello!")
        if result.success:
            print(f"Sent! Message ID: {result.message_id}")
        else:
            print(f"Failed: {result.error}")
        ```
    """

    success: bool = Field(description="Whether the message was sent successfully")
    message_id: Optional[str] = Field(default=None, description="Platform-assigned message ID, if available")
    error: Optional[str] = Field(default=None, description="Error message if the send failed")
    status_code: Optional[int] = Field(default=None, description="HTTP status code from the platform API")
    raw_response: Optional[dict[str, Any]] = Field(default=None, description="Raw JSON response from the platform API")
