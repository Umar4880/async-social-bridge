"""
socialbridge.meta — Unified webhook parser for Meta platforms.

MetaParser inherits from BaseParser and normalizes WhatsApp, Messenger,
and Instagram webhook payloads into IncomingMessage objects.
"""

from __future__ import annotations

from socialbridge.base import BaseParser
from socialbridge.exceptions import ParseError
from socialbridge.models import IncomingMessage


class MetaParser(BaseParser):
    """
    Parser for all Meta platform webhooks (WhatsApp, Messenger, Instagram).

    Automatically detects the payload format and routes to the correct
    internal handler.

    Example:
        ```python
        from socialbridge.meta import MetaParser

        parser = MetaParser()
        messages = parser.parse(payload)

        for msg in messages:
            print(f"{msg.platform}: {msg.sender_id} said '{msg.text}'")
        ```
    """

    def parse(self, payload: dict) -> list[IncomingMessage]:
        """
        Parse a raw Meta webhook payload into normalized IncomingMessage objects.

        Handles:
        - WhatsApp payloads (entries with "changes" key)
        - Messenger/Instagram payloads (entries with "messaging" key)

        Args:
            payload: The raw JSON body from Meta's webhook POST request.

        Returns:
            A list of IncomingMessage objects extracted from the payload.

        Raises:
            ParseError: If the payload structure is unrecognizable.
        """
        messages: list[IncomingMessage] = []

        entries = payload.get("entry")
        if not entries or not isinstance(entries, list):
            raise ParseError(
                "Invalid webhook payload: missing or empty 'entry' field",
                details={"payload_keys": list(payload.keys())},
            )

        for entry in entries:
            if "changes" in entry:
                messages.extend(self._parse_whatsapp_entry(entry))
            elif "messaging" in entry:
                messages.extend(self._parse_messenger_entry(entry))

        return messages

    def _parse_whatsapp_entry(self, entry: dict) -> list[IncomingMessage]:
        """Extract messages from a WhatsApp-style webhook entry."""
        messages: list[IncomingMessage] = []

        for change in entry.get("changes", []):
            value = change.get("value", {})
            if "messages" not in value:
                continue

            receiver_id = value.get("metadata", {}).get("phone_number_id", "")
            contact_names = {
                c.get("wa_id"): c.get("profile", {}).get("name")
                for c in value.get("contacts", [])
            }

            for msg in value["messages"]:
                sender_id = msg.get("from", "")
                text = msg.get("text", {}).get("body", "")

                if not sender_id:
                    continue

                messages.append(
                    IncomingMessage(
                        platform="whatsapp",
                        sender_id=sender_id,
                        receiver_id=receiver_id,
                        text=text,
                        metadata={
                            "sender_name": contact_names.get(sender_id),
                        },
                        raw=msg,
                    )
                )

        return messages

    def _parse_messenger_entry(self, entry: dict) -> list[IncomingMessage]:
        """Extract messages from a Messenger/Instagram-style webhook entry."""
        messages: list[IncomingMessage] = []

        receiver_id = entry.get("id", "")

        for event in entry.get("messaging", []):
            sender_id = event.get("sender", {}).get("id", "")
            message = event.get("message", {})
            text = message.get("text", "")

            if not sender_id or not text:
                continue

            messages.append(
                IncomingMessage(
                    platform="messenger",
                    sender_id=sender_id,
                    receiver_id=receiver_id,
                    text=text,
                    raw=event,
                )
            )

        return messages
