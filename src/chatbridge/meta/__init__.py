"""
chatbridge.meta — Meta platform adapters (WhatsApp, Messenger, Instagram).
"""

from chatbridge.meta.whatsapp import WhatsAppAdapter
from chatbridge.meta.messenger import MessengerAdapter
from chatbridge.meta.instagram import InstagramAdapter
from chatbridge.meta.parser import parse_webhook

__all__ = ["WhatsAppAdapter", "MessengerAdapter", "InstagramAdapter", "parse_webhook"]
