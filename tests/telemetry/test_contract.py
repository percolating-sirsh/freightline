"""Contract tests for Telemetry. Each docstring starts with the clause it tests."""
from tests.util import real


def test_telemetry_is_built():
    """TEL-0: telemetry exposes build()."""
    assert callable(real("telemetry"))
