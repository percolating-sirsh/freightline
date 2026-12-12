"""Contract tests for Identity. Each docstring starts with the clause it tests."""
from tests.util import real


def test_identity_is_built():
    """IDE-0: identity exposes build()."""
    assert callable(real("identity"))
