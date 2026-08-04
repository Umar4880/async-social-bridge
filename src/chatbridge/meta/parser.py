"""
chatbridge - Async messaging adapters for Meta platforms.

Webhook payload parser that normalizes Meta's nested JSON into clean IncomingMessage objects.
"""

from __future__ import annotations

from chatbridge.exceptions import ParseError
from chatbridge.models import IncomingMessage


def parse_webhook(payload: dict) -> list[IncomingMessage]:
    """
    Parse a raw Meta webhook payload into a list of normalized IncomingMessage objects.
    
    Handles both WhatsApp (`changes` format) and Messenger/Instagram (`messaging` format).
    
    Args:
        payload: The raw JSON body from Meta's webhook POST request.
        
    Returns:
        A list of IncomingMessage objects extracted from the payload.
        
    Raises:
        ParseError: If the payload structure is unrecognizable.
        
    Example:
        ```python
        from chatbridge.meta.parser import parse_webhook
        
        payload = await request.json()
        messages = parse_webhook(payload)
        
        for msg in messages:
            print(f"{msg.platform}: {msg.sender_id} said '{msg.text}'")
        ```
    """
    messages: list[IncomingMessage] = []

    entries = payload.get("entry")
    if not entries or not isinstance(entries, list):
        raise ParseError("Invalid webhook payload: missing or empty 'entry' field", details={"payload_keys": list(payload.keys())})

    for entry in entries:
        # WhatsApp payloads use "changes"
        if "changes" in entry:
            messages.extend(_parse_whatsapp_entry(entry))
        # Messenger / Instagram payloads use "messaging"
        elif "messaging" in entry:
            messages.extend(_parse_messenger_entry(entry))

    return messages


def _parse_whatsapp_entry(entry: dict) -> list[IncomingMessage]:
    """Extract messages from a WhatsApp-style webhook entry."""
    messages: list[IncomingMessage] = []

    for change in entry.get("changes", []):
        value = change.get("value", {})
        if "messages" not in value:
            continue

        receiver_id = value.get("metadata", {}).get("phone_number_id", "")

        # Build a lookup of contact names
        contact_names: dict[str, str] = {}
        for contact in value.get("contacts", []):
            wa_id = contact.get("wa_id", "")
            name = contact.get("profile", {}).get("name")
            if wa_id and name:
                contact_names[wa_id] = name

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
                    sender_name=contact_names.get(sender_id),
                    raw=msg,
                )
            )

    return messages


def _parse_messenger_entry(entry: dict) -> list[IncomingMessage]:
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
                sender_name=None,
                raw=event,
            )
        )

    return messages
