"""Focused session boundary checks."""
import pytest
from freightline.identity._impl import build
from freightline.utilities._impl import build as values
from freightline.utilities.interface import DomainError


def test_signed_roles_and_rejections() -> None:
    identity = build("a-secret-at-least-thirty-two-characters", values())
    for username in ("operator", "manager", "viewer", "outsider"):
        principal, token = identity.login(username, "freightline")
        assert identity.authenticate(token) == principal
        with pytest.raises(DomainError):
            identity.authenticate(token[:-1] + ("0" if token[-1] != "0" else "1"))
    with pytest.raises(DomainError):
        identity.login("manager", "wrong")
    with pytest.raises(DomainError):
        identity.login("missing", "freightline")
