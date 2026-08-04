from socialbridge.meta.parser import MetaParser
from socialbridge.exceptions import ParseError

import pytest


class TestParseWhatsApp:

    def setup_method(self):
        self.parser = MetaParser()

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

        messages = self.parser.parse(payload)

        assert len(messages) == 1
        msg = messages[0]
        assert msg.platform == "whatsapp"
        assert msg.sender_id == "sender_456"
        assert msg.receiver_id == "phone_123"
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

        messages = self.parser.parse(payload)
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
                                "statuses": [{"id": "wamid.123", "status": "delivered"}],
                            }
                        }
                    ]
                }
            ]
        }

        messages = self.parser.parse(payload)
        assert messages == []


class TestParseMessenger:

    def setup_method(self):
        self.parser = MetaParser()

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

        messages = self.parser.parse(payload)

        assert len(messages) == 1
        msg = messages[0]
        assert msg.platform == "messenger"
        assert msg.sender_id == "user_101"
        assert msg.receiver_id == "page_789"
        assert msg.text == "Hey there!"

    def test_parse_skips_events_without_text(self):
        payload = {
            "entry": [
                {
                    "id": "page_789",
                    "messaging": [
                        {
                            "sender": {"id": "user_101"},
                            "delivery": {"watermark": 1234567890},
                        }
                    ],
                }
            ]
        }

        messages = self.parser.parse(payload)
        assert messages == []


class TestParseErrors:

    def setup_method(self):
        self.parser = MetaParser()

    def test_missing_entry_raises_parse_error(self):
        with pytest.raises(ParseError):
            self.parser.parse({})

    def test_empty_entry_raises_parse_error(self):
        with pytest.raises(ParseError):
            self.parser.parse({"entry": []})


class TestMixedPayload:

    def setup_method(self):
        self.parser = MetaParser()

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

        messages = self.parser.parse(payload)

        assert len(messages) == 2
        assert messages[0].platform == "whatsapp"
        assert messages[1].platform == "messenger"
