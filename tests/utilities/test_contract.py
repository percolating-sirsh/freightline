"""Contract tests for Utilities. Each docstring starts with the clause it tests."""
from tests.util import real


def test_utilities_is_built():
    """UTI-0: utilities exposes build()."""
    assert callable(real("utilities"))
