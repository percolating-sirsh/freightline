"""Contract tests for Console. Each docstring starts with the clause it tests."""
from tests.util import real


def test_console_is_built():
    """CON2-0: console exposes build()."""
    assert callable(real("console"))
