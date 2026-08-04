from socialbridge.models import IncomingMessage, SendResult


class TestIncomingMessage:

    def test_create_with_required_fields(self):
        msg = IncomingMessage(
            platform="whatsapp",
            sender_id="123",
            receiver_id="456",
        )
        assert msg.platform == "whatsapp"
        assert msg.sender_id == "123"
        assert msg.receiver_id == "456"
        assert msg.text == ""
        assert msg.metadata == {}
        assert msg.raw is None
        assert msg.timestamp is not None

    def test_create_with_all_fields(self):
        msg = IncomingMessage(
            platform="messenger",
            sender_id="user_1",
            receiver_id="page_1",
            metadata={"sender_name": "Umar"},
            text="Hello!",
            raw={"key": "value"},
        )
        assert msg.sender_id == "user_1"
        assert msg.text == "Hello!"
        assert msg.metadata.get("sender_name") == "Umar"
        assert msg.raw == {"key": "value"}


class TestSendResult:

    def test_success_result(self):
        result = SendResult(
            success=True,
            metadata={"message_id": "wamid.123"},
            status_code=200,
        )
        assert result.success is True
        assert result.metadata.get("message_id") == "wamid.123"
        assert result.error is None

    def test_failure_result(self):
        result = SendResult(
            success=False,
            error="Token expired",
            status_code=401,
        )
        assert result.success is False
        assert result.error == "Token expired"
        assert result.metadata == {}
