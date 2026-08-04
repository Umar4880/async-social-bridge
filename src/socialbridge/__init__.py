"""
socialbridge — Async messaging adapters for social platforms.

A lightweight, async-first Python library for sending and receiving messages
across social messaging platforms (WhatsApp, Messenger, Instagram, and more).

Quick Start:
    ```python
    from socialbridge.meta import MetaAdapter, MetaParser
    from socialbridge.models import OutgoingMessage

    # Parse incoming webhook
    parser = MetaParser()
    messages = parser.parse(payload)
    for msg in messages:
        print(f"{msg.platform}: {msg.sender_id} said '{msg.text}'")

    # Send a reply
    async with MetaAdapter(access_token="...") as meta:
        outgoing = OutgoingMessage(
            platform="whatsapp",
            receiver_id="phone_number_id",
            to="sender_id",
            text="Hello from socialbridge!"
        )
        await meta.send_text_message(outgoing)
    ```
"""

from socialbridge.base import BaseAdapter, BaseParser
from socialbridge.models import IncomingMessage, OutgoingMessage, SendResult
from socialbridge.exceptions import SocialBridgeError, SendError, ParseError, AuthenticationError

__version__ = "0.1.1"

__all__ = [
    "BaseAdapter",
    "BaseParser",
    "IncomingMessage",
    "OutgoingMessage",
    "SendResult",
    "SocialBridgeError",
    "SendError",
    "ParseError",
    "AuthenticationError",
]
