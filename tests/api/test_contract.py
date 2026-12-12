"""Contract tests for Api. Each docstring starts with the clause it tests."""
from tests.util import real


def test_api_is_built():
    """API-0: api exposes build()."""
    assert callable(real("api"))
