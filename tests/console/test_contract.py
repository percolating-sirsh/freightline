from tests.util import real


def test_terminal_assets_and_traversal() -> None:
    """CON2-1: Terminal entry renders while traversal cannot expose private files."""
    console = real("console")()
    asset = console.asset("/")
    assert asset is not None and b"FREIGHTLINE" in asset[0].upper()
    assert "text/html" in asset[1]
    assert console.asset("/../../.env") is None
