"""The test of the project module: the schematic is there and names its package."""
import json
import os


def test_schematic_names_the_package() -> None:
    """PRJ-0: .p8/schematic.json is readable and names the package freightline."""
    with open(os.path.join(os.path.dirname(__file__), "..", "..", ".p8", "schematic.json")) as f:
        assert json.load(f)["package"] == "freightline"
