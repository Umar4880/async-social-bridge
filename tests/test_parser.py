"""Tests for chatbridge.meta.parser — webhook payload parsing."""

import pytest
from chatbridge.meta.parser import parse_webhook
from chatbridge.exceptions import ParseError


class TestParseWhatsApp:
    """Tests for WhatsApp webhook payload parsing."""

    def test_parse_simple_text_message(self):
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "metadata": {"phone_number_id": "phone_123"},
                                "contacts": [
                                    {"wa_id": "sender_456", "profile": {"name": "Umar"}}
                                ],
                                "messages": [
                                    {
                                        "from": "sender_456",
                                        "text": {"body": "Hello!"},
                                    }
                                ],
                            }
                        }
                    ]
                }
            ]
        }

        messages = parse_webhook(payload)

        assert len(messages) == 1
        msg = messages[0]
        assert msg.platform == "whatsapp"
        assert msg.metadata.get("sender_id") == "sender_456"
        assert msg.metadata.get("receiver_id") == "phone_123"
        assert msg.text == "Hello!"
        assert msg.metadata.get("sender_name") == "Umar"

    def test_parse_multiple_messages(self):
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "metadata": {"phone_number_id": "phone_123"},
                                "contacts": [],
                                "messages": [
                                    {"from": "a", "text": {"body": "First"}},
                                    {"from": "b", "text": {"body": "Second"}},
                                ],
                            }
                        }
                    ]
                }
            ]
        }

        messages = parse_webhook(payload)
        assert len(messages) == 2
        assert messages[0].text == "First"
        assert messages[1].text == "Second"

    def test_parse_entry_without_messages_returns_empty(self):
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "metadata": {"phone_number_id": "phone_123"},
                                "statuses": [{"id": "msg_1", "status": "delivered"}],
                            }
                        }
                    ]
                }
            ]
        }

        messages = parse_webhook(payload)
        assert len(messages) == 0


class TestParseMessenger:
    """Tests for Messenger webhook payload parsing."""

    def test_parse_simple_text_message(self):
        payload = {
            "entry": [
                {
                    "id": "page_789",
                    "messaging": [
                        {
                            "sender": {"id": "user_101"},
                            "message": {"text": "Hey there!"},
                        }
                    ],
                }
            ]
        }

        messages = parse_webhook(payload)

        assert len(messages) == 1
        msg = messages[0]
        assert msg.platform == "messenger"
        assert msg.metadata.get("sender_id") == "user_101"
        assert msg.metadata.get("receiver_id") == "page_789"
        assert msg.text == "Hey there!"
        assert msg.metadata.get("sender_name") is None

    def test_parse_skips_events_without_text(self):
        payload = {
            "entry": [
                {
                    "id": "page_789",
                    "messaging": [
                        {
                            "sender": {"id": "user_101"},
                            "delivery": {"mids": ["mid.123"]},
                        }
                    ],
                }
            ]
        }

        messages = parse_webhook(payload)
        assert len(messages) == 0


class TestParseErrors:
    """Tests for error handling in webhook parsing."""

    def test_missing_entry_raises_parse_error(self):
        with pytest.raises(ParseError, match="missing or empty 'entry'"):
            parse_webhook({})

    def test_empty_entry_raises_parse_error(self):
        with pytest.raises(ParseError, match="missing or empty 'entry'"):
            parse_webhook({"entry": []})


class TestMixedPayload:
    """Tests for payloads containing both WhatsApp and Messenger entries."""

    def test_parse_mixed_entries(self):
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "metadata": {"phone_number_id": "phone_123"},
                                "contacts": [],
                                "messages": [
                                    {"from": "wa_user", "text": {"body": "WA msg"}},
                                ],
                            }
                        }
                    ]
                },
                {
                    "id": "page_789",
                    "messaging": [
                        {
                            "sender": {"id": "fb_user"},
                            "message": {"text": "FB msg"},
                        }
                    ],
                },
            ]
        }

        messages = parse_webhook(payload)
        assert len(messages) == 2
        assert messages[0].platform == "whatsapp"
        assert messages[0].text == "WA msg"
        assert messages[1].platform == "messenger"
        assert messages[1].text == "FB msg"
