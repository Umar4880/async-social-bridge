"""
chatbridge - Async messaging adapters for Meta platforms.

Facebook Messenger Send API adapter.
"""

from __future__ import annotations

from chatbridge.base import BaseAdapter
from chatbridge.exceptions import SendError
from chatbridge.models import SendResult

META_GRAPH_API = "https://graph.facebook.com/v20.0"


class MessengerAdapter(BaseAdapter):
    """
    Adapter for the Facebook Messenger Send API.
    
    Example:
        ```python
        from chatbridge.meta import MessengerAdapter
        
        async with MessengerAdapter(access_token="your_token") as fb:
            result = await fb.send_text(
                page_id="your_page_id",
                to="recipient_psid",
                text="Hello from chatbridge!"
            )
            print(result.success)  # True
        ```
    """

    def __init__(self, access_token: str, timeout: float = 30.0):
        super().__init__(access_token=access_token, base_url=META_GRAPH_API, timeout=timeout)

    async def send_text(self, receiver_id: str, to: str, text: str) -> SendResult:
        """
        Send a text message via the Messenger Send API.
        
        Args:
            receiver_id: The Facebook Page ID (the sender).
            to: The recipient's Page-Scoped User ID (PSID).
            text: The text content of the message.
            
        Returns:
            SendResult with success status and message details.
            
        Raises:
            SendError: If the API returns a non-200 status code.
        """
        url = f"/{receiver_id}/messages"
        payload = {
            "recipient": {"id": to},
            "message": {"text": text},
            "access_token": self.access_token,
        }

        resp = await self._client.post(url, json=payload)

        if resp.status_code != 200:
            raise SendError(
                message=f"Messenger API returned {resp.status_code}",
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
