import pytest
from freightline.utilities.interface import DomainError
from tests.util import real


def test_signed_tenant_session() -> None:
    """IDE-1: Correct credentials round-trip; forged tokens and wrong passwords fail."""
    identity = real("identity")("test-secret-at-least-thirty-two-characters", real("utilities")())
    actor, token = identity.login("operator", "freightline")
    assert actor.role == "operator" and actor.tenant_id == "north"
    assert identity.authenticate(token) == actor
    with pytest.raises(DomainError):
        identity.authenticate(token + "forged")
    with pytest.raises(DomainError):
        identity.login("operator", "wrong")
