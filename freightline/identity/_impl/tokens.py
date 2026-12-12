"""Strict HMAC authentication for bounded, expiring session envelopes."""
import base64
import hashlib
import hmac
import secrets
from datetime import datetime
from pydantic import BaseModel, ConfigDict, ValidationError
from freightline.utilities.interface import DomainError, Utilities


class Envelope(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    subject: str
    expires: int
    nonce: str


def denied() -> DomainError:
    return DomainError("UNAUTHENTICATED", "Sign in with a valid session.", 401)


class Tokens:
    def __init__(self, secret: str, utilities: Utilities) -> None:
        if len(secret) < 32:
            raise DomainError("CONFIGURATION", "Session secret must contain at least 32 characters.", 500)
        self.secret = secret.encode()
        self.utilities = utilities

    def now(self) -> int:
        return int(datetime.fromisoformat(self.utilities.utc_now()).timestamp())

    def issue(self, username: str) -> str:
        envelope = Envelope(subject=username, expires=self.now() + 28800, nonce=secrets.token_hex(16))
        payload = base64.urlsafe_b64encode(envelope.model_dump_json().encode()).decode()
        signature = hmac.new(self.secret, payload.encode(), hashlib.sha256).hexdigest()
        return payload + "." + signature

    def subject(self, token: str) -> str:
        if not token.isascii() or len(token) > 2048 or token.count(".") != 1:
            raise denied()
        payload, signature = token.split(".")
        expected = hmac.new(self.secret, payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise denied()
        try:
            decoded = base64.b64decode(payload, altchars=b"-_", validate=True)
            envelope = Envelope.model_validate_json(decoded)
        except (ValueError, ValidationError, UnicodeDecodeError):
            raise denied() from None
        if envelope.expires <= self.now():
            raise denied()
        return envelope.subject
