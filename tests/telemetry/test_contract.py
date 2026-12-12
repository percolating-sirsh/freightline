from tests.util import real


def test_request_id_sanitized() -> None:
    """TEL-1: Unsafe incoming IDs are replaced and safe IDs preserved."""
    telemetry = real("telemetry")()
    assert telemetry.request_id("request-123") == "request-123"
    assert "\n" not in telemetry.request_id("bad\nheader")
