"""
socialbridge — Async messaging adapters for social platforms.

Exception hierarchy for clean error handling.
"""


class SocialBridgeError(Exception):
    """Base exception for all socialbridge errors."""

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class SendError(SocialBridgeError):
    """Raised when sending a message to a platform fails."""

    def __init__(self, message: str, status_code: int | None = None, response_body: str | None = None):
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(
            message,
            details={"status_code": status_code, "response_body": response_body},
        )


class ParseError(SocialBridgeError):
    """Raised when a webhook payload cannot be parsed."""
    pass


class AuthenticationError(SocialBridgeError):
    """Raised when the access token is invalid or expired."""
    pass
