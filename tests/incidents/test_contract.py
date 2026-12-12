"""Contract tests for Incidents. Each docstring starts with the clause it tests."""
from tests.util import real


def test_incidents_is_built():
    """INC-0: incidents exposes build()."""
    assert callable(real("incidents"))
