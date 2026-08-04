"""
socialbridge.meta — Unified Meta platform adapter.

One adapter class for WhatsApp, Messenger, and Instagram.
"""

from __future__ import annotations

from socialbridge.base import BaseAdapter
from socialbridge.exceptions import SendError
from socialbridge.models import OutgoingMessage, SendResult

META_GRAPH_API = "https://graph.facebook.com/v20.0"

_SUPPORTED_PLATFORMS = {"whatsapp", "messenger", "instagram"}


class MetaAdapter(BaseAdapter):
    """
    Unified adapter for all Meta messaging platforms (WhatsApp, Messenger, Instagram).

    Instead of instantiating separate adapters per platform, use this single class.
    It routes to the correct API endpoint and payload format based on the `platform` argument.

    Example:
        ```python
        from socialbridge.meta import MetaAdapter, MetaParser
        from socialbridge.models import OutgoingMessage

        parser = MetaParser()
        messages = parser.parse(payload)

        async with MetaAdapter(access_token="...") as meta:
            for msg in messages:
                outgoing = OutgoingMessage(
                    platform=msg.platform,
                    receiver_id=msg.receiver_id,
                    to=msg.sender_id,
                    text="Got your message!"
                )
                await meta.send_text_message(outgoing)
        ```
    """

    def __init__(self, access_token: str, timeout: float = 30.0):
        super().__init__(
            access_token=access_token,
            base_url=META_GRAPH_API,
            timeout=timeout,
        )

    async def send_text_message(self, message: OutgoingMessage) -> SendResult:
        """
        Send a text message on any Meta platform.

        Args:
            message: The OutgoingMessage payload.

        Returns:
            SendResult with success status and metadata.

        Raises:
            ValueError: If platform is not supported.
            SendError: If the API returns a non-200 status code.
        """
        if message.platform not in _SUPPORTED_PLATFORMS:
            raise ValueError(
                f"Unsupported platform: '{message.platform}'. Must be one of: {_SUPPORTED_PLATFORMS}"
            )

        if message.platform == "whatsapp":
            return await self._send_whatsapp(message.receiver_id, message.to, message.text)
        else:
            return await self._send_messenger(message.receiver_id, message.to, message.text)

    async def _send_whatsapp(self, phone_number_id: str, to: str, text: str) -> SendResult:
        """Send via WhatsApp Business Cloud API."""
        url = f"/{phone_number_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text},
        }
        headers = {"Authorization": f"Bearer {self.access_token}"}

        resp = await self._client.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            raise SendError(
                message=f"WhatsApp API returned {resp.status_code}",
                status_code=resp.status_code,
                response_body=resp.text,
            )

        data = resp.json()
        message_id = data.get("messages", [{}])[0].get("id")

        return SendResult(
            success=True,
            metadata={"message_id": message_id},
            status_code=resp.status_code,
            raw_response=data,
        )

    async def _send_messenger(self, page_id: str, to: str, text: str) -> SendResult:
        """Send via Messenger/Instagram Send API (same format for both)."""
        url = f"/{page_id}/messages"
        payload = {
            "recipient": {"id": to},
            "message": {"text": text},
            "access_token": self.access_token,
        }

        resp = await self._client.post(url, json=payload)

        if resp.status_code != 200:
            raise SendError(
                message=f"Meta Send API returned {resp.status_code}",
                status_code=resp.status_code,
                response_body=resp.text,
            )

        data = resp.json()

        return SendResult(
            success=True,
            metadata={"message_id": data.get("message_id")},
            status_code=resp.status_code,
            raw_response=data,
        )
