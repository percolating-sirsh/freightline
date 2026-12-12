"""Contract tests for Approvals. Each docstring starts with the clause it tests."""
from tests.util import real


def test_approvals_is_built():
    """APP-0: approvals exposes build()."""
    assert callable(real("approvals"))
