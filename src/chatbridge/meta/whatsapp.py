"""
chatbridge - Async messaging adapters for Meta platforms.

WhatsApp Business Cloud API adapter.
"""

from __future__ import annotations

from chatbridge.base import BaseAdapter
from chatbridge.exceptions import SendError
from chatbridge.models import SendResult

META_GRAPH_API = "https://graph.facebook.com/v20.0"


class WhatsAppAdapter(BaseAdapter):
    """
    Adapter for the WhatsApp Business Cloud API.
    
    Example:
        ```python
        from chatbridge.meta import WhatsAppAdapter
        
        async with WhatsAppAdapter(access_token="your_token") as wa:
            result = await wa.send_text(
                phone_number_id="1234567890",
                to="0987654321",
                text="Hello from chatbridge!"
            )
            print(result.success)  # True
        ```
    """

    def __init__(self, access_token: str, timeout: float = 30.0):
        super().__init__(access_token=access_token, base_url=META_GRAPH_API, timeout=timeout)

    async def send_text(self, receiver_id: str, to: str, text: str) -> SendResult:
        """
        Send a text message via the WhatsApp Business Cloud API.
        
        Args:
            receiver_id: The WhatsApp Business phone number ID (the sender).
            to: The recipient's phone number (e.g., "1234567890").
            text: The text content of the message.
            
        Returns:
            SendResult with success status and message details.
            
        Raises:
            SendError: If the API returns a non-200 status code.
        """
        url = f"/{receiver_id}/messages"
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
        message_id = None
        if "messages" in data and len(data["messages"]) > 0:
            message_id = data["messages"][0].get("id")

        return SendResult(
            success=True,
            metadata={"message_id": message_id},
            status_code=resp.status_code,
            raw_response=data,
        )
