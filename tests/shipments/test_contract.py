"""Contract tests for Shipments. Each docstring starts with the clause it tests."""
from tests.util import real


def test_shipments_is_built():
    """SHI-0: shipments exposes build()."""
    assert callable(real("shipments"))
