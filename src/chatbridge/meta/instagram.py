"""
chatbridge - Async messaging adapters for Meta platforms.

Instagram Messaging API adapter.
"""

from __future__ import annotations

from chatbridge.base import BaseAdapter
from chatbridge.exceptions import SendError
from chatbridge.models import SendResult

META_GRAPH_API = "https://graph.facebook.com/v20.0"


class InstagramAdapter(BaseAdapter):
    """
    Adapter for the Instagram Messaging API.
    
    Example:
        ```python
        from chatbridge.meta import InstagramAdapter
        
        async with InstagramAdapter(access_token="your_token") as ig:
            result = await ig.send_text(
                ig_account_id="your_ig_account_id",
                to="recipient_igsid",
                text="Hello from chatbridge!"
            )
            print(result.success)  # True
        ```
    """

    def __init__(self, access_token: str, timeout: float = 30.0):
        super().__init__(access_token=access_token, base_url=META_GRAPH_API, timeout=timeout)

    async def send_text(self, receiver_id: str, to: str, text: str) -> SendResult:
        """
        Send a text message via the Instagram Messaging API.
        
        Args:
            receiver_id: The Instagram Professional Account ID (the sender).
            to: The recipient's Instagram-Scoped User ID (IGSID).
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
                message=f"Instagram API returned {resp.status_code}",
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
