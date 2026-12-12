"""IDE-1: Signed expiring demo sessions carry verified tenant and role.
Build: build(secret: str, utilities: Utilities) -> Identity.
Demo usernames operator, manager, viewer (tenant north); outsider (tenant south).
All demo passwords freightline. Tokens expire in 8h; invalid/expired => UNAUTHENTICATED 401.
"""
from typing import Protocol
from freightline.utilities.interface import Principal

class Identity(Protocol):
    def login(self, username: str, password: str) -> tuple[Principal, str]: ...
    def authenticate(self, token: str) -> Principal: ...
