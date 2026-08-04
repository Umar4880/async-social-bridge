"""
chatbridge — Async messaging adapters for Meta platforms.

A lightweight, async-first Python library for sending and receiving messages
from WhatsApp, Messenger, and Instagram via the Meta Graph API.

Quick Start:
    ```python
    from chatbridge.meta import WhatsAppAdapter, MessengerAdapter, parse_webhook

    # Parse incoming webhook
    messages = parse_webhook(payload)
    for msg in messages:
        print(f"{msg.platform}: {msg.sender_id} said '{msg.text}'")

    # Send a reply
    async with WhatsAppAdapter(access_token="...") as wa:
        result = await wa.send_text(
            phone_number_id="...",
            to="...",
            text="Hello from chatbridge!"
        )
    ```
"""

from chatbridge.base import BaseAdapter
from chatbridge.models import IncomingMessage, SendResult
from chatbridge.exceptions import ChatbridgeError, SendError, ParseError, AuthenticationError

__version__ = "0.1.0"

__all__ = [
    "BaseAdapter",
    "IncomingMessage",
    "SendResult",
    "ChatbridgeError",
    "SendError",
    "ParseError",
    "AuthenticationError",
]
