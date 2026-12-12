from datetime import datetime
from tests.util import real


def test_money_and_utc() -> None:
    """UTI-1: Minor-unit money stays exact and clock returns aware UTC."""
    service = real("utilities")()
    assert "1.23" in service.money(123)
    assert datetime.fromisoformat(service.utc_now().replace("Z", "+00:00")).utcoffset().total_seconds() == 0
