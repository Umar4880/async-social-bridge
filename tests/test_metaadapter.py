import pytest
from unittest.mock import AsyncMock, MagicMock

from socialbridge.meta.adapter import MetaAdapter
from socialbridge.models import OutgoingMessage
from socialbridge.exceptions import SendError


class TestMetaAdapterRouting:

    @pytest.mark.anyio
    async def test_unsupported_platform_raises_value_error(self):
        adapter = MetaAdapter(access_token="test_token")
        msg = OutgoingMessage(platform="telegram", receiver_id="x", to="y", text="z")
        with pytest.raises(ValueError, match="Unsupported platform"):
            await adapter.send_text_message(msg)


class TestMetaAdapterWhatsApp:

    @pytest.mark.anyio
    async def test_send_whatsapp_success(self):
        adapter = MetaAdapter(access_token="test_token")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "messages": [{"id": "wamid.test123"}]
        }
        mock_response.text = ""

        adapter._client.post = AsyncMock(return_value=mock_response)

        msg = OutgoingMessage(
            platform="whatsapp",
            receiver_id="phone_123",
            to="sender_456",
            text="Hello!",
        )
        result = await adapter.send_text_message(msg)

        assert result.success is True
        assert result.metadata.get("message_id") == "wamid.test123"
        assert result.status_code == 200

        # Verify WhatsApp-specific payload
        call_args = adapter._client.post.call_args
        assert "/phone_123/messages" in call_args[0][0]
        payload = call_args[1]["json"]
        assert payload["messaging_product"] == "whatsapp"
        assert payload["to"] == "sender_456"
        assert payload["text"]["body"] == "Hello!"

    @pytest.mark.anyio
    async def test_send_whatsapp_failure_raises_send_error(self):
        adapter = MetaAdapter(access_token="test_token")

        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"

        adapter._client.post = AsyncMock(return_value=mock_response)

        msg = OutgoingMessage(
            platform="whatsapp",
            receiver_id="phone_123",
            to="sender_456",
            text="Hello!",
        )

        with pytest.raises(SendError) as exc_info:
            await adapter.send_text_message(msg)
        assert exc_info.value.status_code == 401


class TestMetaAdapterMessenger:

    @pytest.mark.anyio
    async def test_send_messenger_success(self):
        adapter = MetaAdapter(access_token="test_token")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"message_id": "mid.test456"}
        mock_response.text = ""

        adapter._client.post = AsyncMock(return_value=mock_response)

        msg = OutgoingMessage(
            platform="messenger",
            receiver_id="page_789",
            to="user_101",
            text="Hey there!",
        )
        result = await adapter.send_text_message(msg)

        assert result.success is True
        assert result.metadata.get("message_id") == "mid.test456"

        # Verify Messenger-specific payload
        call_args = adapter._client.post.call_args
        payload = call_args[1]["json"]
        assert payload["recipient"]["id"] == "user_101"
        assert payload["message"]["text"] == "Hey there!"
        assert payload["access_token"] == "test_token"

    @pytest.mark.anyio
    async def test_send_instagram_uses_messenger_format(self):
        """Instagram uses the exact same Send API format as Messenger."""
        adapter = MetaAdapter(access_token="test_token")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"message_id": "ig.test789"}
        mock_response.text = ""

        adapter._client.post = AsyncMock(return_value=mock_response)

        msg = OutgoingMessage(
            platform="instagram",
            receiver_id="ig_account_123",
            to="ig_user_456",
            text="Hello from IG!",
        )
        result = await adapter.send_text_message(msg)

        assert result.success is True
        assert result.metadata.get("message_id") == "ig.test789"
